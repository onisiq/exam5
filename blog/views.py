from rest_framework import viewsets, status
from rest_framework.decorators import action
from rest_framework.response import Response
from rest_framework.permissions import IsAuthenticatedOrReadOnly, IsAuthenticated
from django.shortcuts import get_object_or_404
from .models import Post, Comment
from .serializers import (
    PostListSerializer,
    PostDetailSerializer,
    PostCreateUpdateSerializer,
    CommentSerializer,
    UserSerializer
)
from .permissions import IsAuthorOrReadOnly, IsAuthorOrReadOnlyComment


class PostViewSet(viewsets.ModelViewSet):
    """
    ViewSet for Post model.
    - GET /api/v1/posts/ - List all published posts
    - POST /api/v1/posts/ - Create new post (authenticated users only)
    - GET /api/v1/posts/{id}/ - Get post detail
    - PUT /api/v1/posts/{id}/ - Update post (author only)
    - DELETE /api/v1/posts/{id}/ - Delete post (author only)
    """
    permission_classes = [IsAuthenticatedOrReadOnly, IsAuthorOrReadOnly]
    
    def get_queryset(self):
        """
        Override queryset to show only published posts to non-authenticated users.
        Authenticated users see all their posts and published posts from others.
        """
        if self.request.user.is_authenticated:
            return Post.objects.filter(
                is_published=True
            ) | Post.objects.filter(author=self.request.user)
        return Post.objects.filter(is_published=True)
    
    def get_serializer_class(self):
        """Return appropriate serializer based on action"""
        if self.action == 'retrieve':
            return PostDetailSerializer
        elif self.action in ['create', 'update', 'partial_update']:
            return PostCreateUpdateSerializer
        return PostListSerializer
    
    def create(self, request, *args, **kwargs):
        """Override create to return detailed response"""
        serializer = self.get_serializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        instance = self.perform_create(serializer)
        # Return with list serializer
        output_serializer = PostListSerializer(instance)
        return Response(output_serializer.data, status=status.HTTP_201_CREATED)
    
    def perform_create(self, serializer):
        """Set the current user as the author and return instance"""
        return serializer.save(author=self.request.user)
    
    @action(detail=True, methods=['post', 'get'], permission_classes=[IsAuthenticatedOrReadOnly])
    def comments(self, request, pk=None):
        """Add or get comments for a post"""
        post = self.get_object()
        
        if request.method == 'POST':
            # Требуется аутентификация для добавления комментария
            if not request.user.is_authenticated:
                return Response(
                    {'detail': 'Authentication required'},
                    status=status.HTTP_401_UNAUTHORIZED
                )
            serializer = CommentSerializer(data=request.data)
            if serializer.is_valid():
                serializer.save(post=post, author=request.user)
                return Response(serializer.data, status=status.HTTP_201_CREATED)
            return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)
        
        else:  # GET
            comments = post.comments.filter(is_approved=True)
            serializer = CommentSerializer(comments, many=True)
            return Response(serializer.data)


class CommentViewSet(viewsets.ModelViewSet):
    """
    ViewSet for Comment model.
    Handles listing, creating, updating, and deleting comments.
    """
    serializer_class = CommentSerializer
    permission_classes = [IsAuthenticatedOrReadOnly, IsAuthorOrReadOnlyComment]
    
    def get_queryset(self):
        """Return all comments - including unapproved for the author"""
        return Comment.objects.all()
    
    def get_object(self):
        """Get object and check permissions"""
        obj = super().get_object()
        self.check_object_permissions(self.request, obj)
        return obj
    
    def perform_create(self, serializer):
        """Set the current user as the author"""
        serializer.save(author=self.request.user)
