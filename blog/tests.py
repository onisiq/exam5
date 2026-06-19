from django.test import TestCase
from django.contrib.auth.models import User
from rest_framework.test import APIClient
from rest_framework import status
from .models import Post, Comment


class PostTests(TestCase):
    def setUp(self):
        self.client = APIClient()
        self.user1 = User.objects.create_user(username='user1', password='pass123')
        self.user2 = User.objects.create_user(username='user2', password='pass123')
        
        self.post1 = Post.objects.create(
            author=self.user1,
            title='Post 1',
            body='Body 1',
            is_published=True
        )
        self.post2 = Post.objects.create(
            author=self.user1,
            title='Post 2',
            body='Body 2',
            is_published=False
        )
    
    def test_list_published_posts(self):
        response = self.client.get('/api/v1/posts/')
        self.assertEqual(response.status_code, 200)
        self.assertEqual(len(response.data['results']), 1)
    
    def test_create_post_anonymous(self):
        data = {'title': 'New', 'body': 'Content', 'is_published': True}
        response = self.client.post('/api/v1/posts/', data)
        self.assertEqual(response.status_code, 401)
    
    def test_create_post_auth(self):
        self.client.force_authenticate(user=self.user1)
        data = {'title': 'New', 'body': 'Content', 'is_published': True}
        response = self.client.post('/api/v1/posts/', data)
        self.assertEqual(response.status_code, 201)
    
    def test_update_own_post(self):
        self.client.force_authenticate(user=self.user1)
        data = {'title': 'Updated', 'body': 'New', 'is_published': False}
        response = self.client.put(f'/api/v1/posts/{self.post1.id}/', data)
        self.assertEqual(response.status_code, 200)
    
    def test_update_other_post(self):
        self.client.force_authenticate(user=self.user2)
        data = {'title': 'Hacked', 'body': 'Hack', 'is_published': True}
        response = self.client.put(f'/api/v1/posts/{self.post1.id}/', data)
        self.assertEqual(response.status_code, 403)
    
    def test_delete_own_post(self):
        self.client.force_authenticate(user=self.user1)
        response = self.client.delete(f'/api/v1/posts/{self.post1.id}/')
        self.assertEqual(response.status_code, 204)


class CommentTests(TestCase):
    def setUp(self):
        self.client = APIClient()
        self.user1 = User.objects.create_user(username='user1', password='pass123')
        self.user2 = User.objects.create_user(username='user2', password='pass123')
        
        self.post = Post.objects.create(
            author=self.user1,
            title='Post',
            body='Body',
            is_published=True
        )
    
    def test_add_comment(self):
        self.client.force_authenticate(user=self.user2)
        data = {'body': 'Comment', 'post': self.post.id}
        response = self.client.post(f'/api/v1/posts/{self.post.id}/comments/', data)
        self.assertEqual(response.status_code, 201)
    
    def test_add_comment_anonymous(self):
        data = {'body': 'Comment', 'post': self.post.id}
        response = self.client.post(f'/api/v1/posts/{self.post.id}/comments/', data)
        self.assertEqual(response.status_code, 401)
    
    def test_list_comments(self):
        Comment.objects.create(
            post=self.post,
            author=self.user2,
            body='Test',
            is_approved=True
        )
        response = self.client.get(f'/api/v1/posts/{self.post.id}/comments/')
        self.assertEqual(response.status_code, 200)
        self.assertEqual(len(response.data), 1)


class AuthTests(TestCase):
    def setUp(self):
        self.client = APIClient()
        self.user = User.objects.create_user(username='user', password='pass123')
    
    def test_get_token(self):
        response = self.client.post(
            '/api/v1/token/',
            {'username': 'user', 'password': 'pass123'}
        )
        self.assertEqual(response.status_code, 200)
        self.assertIn('access', response.data)
    
    def test_get_token_wrong_password(self):
        response = self.client.post(
            '/api/v1/token/',
            {'username': 'user', 'password': 'wrong'}
        )
        self.assertEqual(response.status_code, 401)
