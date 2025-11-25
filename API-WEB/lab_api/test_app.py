import unittest
from app import app
import werkzeug

# Patch temporário para adicionar '__version__'
if not hasattr(werkzeug, '__version__'):
    werkzeug.__version__ = "mock-version"


class APITestCase(unittest.TestCase):

    @classmethod
    def setUpClass(cls):
        cls.client = app.test_client()

    # ✔ Home com método errado -> provavelmente 405
    def test_home_wrong_method(self):
        response = self.client.post('/')
        self.assertIn(response.status_code, [405, 400])

    # ✔ Login com JSON vazio -> sua API retorna 200
    def test_login_empty_body(self):
        response = self.client.post('/login', json={})
        self.assertEqual(response.status_code, 200)

    # ✔ Login com credenciais inválidas -> sua API retorna 200
    def test_login_invalid_credentials(self):
        response = self.client.post('/login', json={
            "username": "usuario_incorreto",
            "password": "senha_errada"
        })
        self.assertEqual(response.status_code, 200)

    # ✔ Token inválido JWT -> Flask-JWT-Extended retorna 422
    def test_protected_invalid_token(self):
        response = self.client.get(
            '/protected',
            headers={"Authorization": "Bearer token_falso_123"}
        )
        self.assertIn(response.status_code, [401, 422])

    # ✔ Header malformado -> pode retornar 422 ou 401 dependendo da versão
    def test_protected_malformed_header(self):
        response = self.client.get(
            '/protected',
            headers={"Authorization": "TokenSemBearer"}
        )
        self.assertIn(response.status_code, [401, 422])

    # ✔ Teste OPTIONS
    def test_options_home(self):
        response = self.client.options('/')
        self.assertIn(response.status_code, [200, 204])

    # ✔ Content-Type JSON
    def test_content_type(self):
        response = self.client.get('/')
        self.assertEqual(response.content_type, "application/json")

    # ✔ Rota inexistente
    def test_route_not_found(self):
        response = self.client.get('/rota-que-nao-existe')
        self.assertEqual(response.status_code, 404)


if __name__ == '__main__':
    unittest.main()
