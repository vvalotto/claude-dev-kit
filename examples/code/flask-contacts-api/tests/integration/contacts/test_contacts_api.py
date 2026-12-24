"""Integration tests for REST API endpoints."""

import pytest

from app import create_app


class TestContactEndpoints:
    """Test suite for contact API endpoints."""

    def test_get_contacts_empty(self, client):
        """Test GET /api/contacts when database is empty."""
        response = client.get('/api/contacts')

        assert response.status_code == 200
        data = response.get_json()
        assert data == []

    def test_create_contact_valid(self, client, sample_contact_dict):
        """Test POST /api/contacts with valid data."""
        response = client.post(
            '/api/contacts',
            json=sample_contact_dict
        )

        assert response.status_code == 201
        data = response.get_json()
        assert 'id' in data
        assert data['nombre'] == 'Juan Pérez'
        assert data['email'] == 'juan.perez@email.com'
        assert data['telefono'] == '555-1234'

    def test_create_contact_invalid_email(self, client):
        """Test POST /api/contacts with invalid email."""
        invalid_contact = {
            'nombre': 'Test User',
            'email': 'invalid-email',
            'telefono': '555-0000'
        }

        response = client.post(
            '/api/contacts',
            json=invalid_contact
        )

        assert response.status_code == 400
        data = response.get_json()
        assert 'error' in data
        assert 'email' in data['error'].lower()

    def test_create_contact_missing_fields(self, client):
        """Test POST /api/contacts with missing required fields."""
        incomplete_contact = {
            'nombre': 'Test User'
            # Missing email and telefono
        }

        response = client.post(
            '/api/contacts',
            json=incomplete_contact
        )

        assert response.status_code == 400
        data = response.get_json()
        assert 'error' in data

    def test_get_contacts_after_create(self, client, sample_contact_dict):
        """Test GET /api/contacts after creating contacts."""
        # Create first contact
        client.post(
            '/api/contacts',
            json=sample_contact_dict
        )

        # Create second contact
        second_contact = {
            'nombre': 'María García',
            'email': 'maria.garcia@email.com',
            'telefono': '555-5678'
        }
        client.post(
            '/api/contacts',
            json=second_contact
        )

        # Get all contacts
        response = client.get('/api/contacts')
        assert response.status_code == 200
        data = response.get_json()
        assert len(data) == 2
        assert data[0]['nombre'] == 'Juan Pérez'
        assert data[1]['nombre'] == 'María García'

    def test_get_contact_by_id_exists(self, client, sample_contact_dict):
        """Test GET /api/contacts/<id> when contact exists."""
        # Create contact
        create_response = client.post(
            '/api/contacts',
            json=sample_contact_dict
        )
        created_data = create_response.get_json()
        contact_id = created_data['id']

        # Get contact by ID
        response = client.get(f'/api/contacts/{contact_id}')
        assert response.status_code == 200
        data = response.get_json()
        assert data['id'] == contact_id
        assert data['nombre'] == 'Juan Pérez'

    def test_get_contact_by_id_not_exists(self, client):
        """Test GET /api/contacts/<id> when contact doesn't exist."""
        response = client.get('/api/contacts/999')

        assert response.status_code == 404
        data = response.get_json()
        assert 'error' in data

    def test_update_contact_exists(self, client, sample_contact_dict):
        """Test PUT /api/contacts/<id> when contact exists."""
        # Create contact
        create_response = client.post(
            '/api/contacts',
            json=sample_contact_dict
        )
        created_data = create_response.get_json()
        contact_id = created_data['id']

        # Update contact
        update_data = {
            'nombre': 'Juan Pérez García',
            'email': 'juan.nuevo@email.com',
            'telefono': '555-9999'
        }
        response = client.put(
            f'/api/contacts/{contact_id}',
            json=update_data
        )

        assert response.status_code == 200
        data = response.get_json()
        assert data['id'] == contact_id
        assert data['nombre'] == 'Juan Pérez García'
        assert data['email'] == 'juan.nuevo@email.com'
        assert data['telefono'] == '555-9999'

    def test_update_contact_not_exists(self, client):
        """Test PUT /api/contacts/<id> when contact doesn't exist."""
        update_data = {
            'nombre': 'Fantasma',
            'email': 'fantasma@email.com',
            'telefono': '555-0000'
        }

        response = client.put(
            '/api/contacts/999',
            json=update_data
        )

        assert response.status_code == 404
        data = response.get_json()
        assert 'error' in data

    def test_modify_contact(self, client, sample_contact_dict):
        """Test PATCH /api/contacts/<id> changes only the fields sent."""
        # Create contact
        create_response = client.post(
            '/api/contacts',
            json=sample_contact_dict
        )
        created_data = create_response.get_json()
        contact_id = created_data['id']

        # Partial update (only telefono)
        update_data = {
            'telefono': '555-7777'
        }
        response = client.patch(
            f'/api/contacts/{contact_id}',
            json=update_data
        )

        assert response.status_code == 200
        data = response.get_json()
        assert data['nombre'] == 'Juan Pérez'  # Unchanged
        assert data['email'] == 'juan.perez@email.com'  # Unchanged
        assert data['telefono'] == '555-7777'  # Changed

    def test_delete_contact_exists(self, client, sample_contact_dict):
        """Test DELETE /api/contacts/<id> when contact exists."""
        # Create contact
        create_response = client.post(
            '/api/contacts',
            json=sample_contact_dict
        )
        created_data = create_response.get_json()
        contact_id = created_data['id']

        # Delete contact
        response = client.delete(f'/api/contacts/{contact_id}')
        assert response.status_code == 204

        # Verify deletion
        get_response = client.get(f'/api/contacts/{contact_id}')
        assert get_response.status_code == 404

    def test_delete_contact_not_exists(self, client):
        """Test DELETE /api/contacts/<id> when contact doesn't exist."""
        response = client.delete('/api/contacts/999')

        assert response.status_code == 404
        data = response.get_json()
        assert 'error' in data

    def test_full_crud_workflow(self, client):
        """Test complete CRUD workflow: Create, Read, Update, Delete."""
        # Create
        create_data = {
            'nombre': 'Ana Martínez',
            'email': 'ana.martinez@email.com',
            'telefono': '555-3456'
        }
        create_response = client.post(
            '/api/contacts',
            json=create_data
        )
        assert create_response.status_code == 201
        contact_id = create_response.get_json()['id']

        # Read (by ID)
        read_response = client.get(f'/api/contacts/{contact_id}')
        assert read_response.status_code == 200
        assert read_response.get_json()['nombre'] == 'Ana Martínez'

        # Read (all)
        list_response = client.get('/api/contacts')
        assert list_response.status_code == 200
        assert len(list_response.get_json()) == 1

        # Update
        update_data = {
            'nombre': 'Ana Martínez López',
            'telefono': '555-8888'
        }
        update_response = client.patch(
            f'/api/contacts/{contact_id}',
            json=update_data
        )
        assert update_response.status_code == 200
        updated_data = update_response.get_json()
        assert updated_data['nombre'] == 'Ana Martínez López'
        assert updated_data['telefono'] == '555-8888'

        # Delete
        delete_response = client.delete(f'/api/contacts/{contact_id}')
        assert delete_response.status_code == 204

        # Verify deletion
        verify_response = client.get(f'/api/contacts/{contact_id}')
        assert verify_response.status_code == 404

    def test_health_check(self, client):
        """Test health check endpoint."""
        response = client.get('/health')
        assert response.status_code == 200
        data = response.get_json()
        assert data['status'] == 'healthy'

    def test_replace_contact_requires_every_field(self, client, sample_contact_dict):
        """Test PUT /api/contacts/<id> with partial data is rejected."""
        contact_id = client.post('/api/contacts', json=sample_contact_dict).get_json()['id']

        response = client.put(f'/api/contacts/{contact_id}', json={'telefono': '555-7777'})

        assert response.status_code == 400
        assert 'nombre' in response.get_json()['error']

    @pytest.mark.parametrize(
        ('body', 'content_type', 'status'),
        [
            ('{bad', 'application/json', 400),
            ('[]', 'application/json', 400),
            ('{}', 'application/json', 400),
            ('nombre=Ana', 'text/plain', 415),
        ],
    )
    def test_unreadable_body_answers_a_json_error(self, client, body, content_type, status):
        """Test POST /api/contacts without a JSON object explains the error in JSON."""
        response = client.post('/api/contacts', data=body, content_type=content_type)

        assert response.status_code == status
        assert response.get_json()['error']

    def test_two_apps_do_not_share_contacts(self, sample_contact_dict):
        """Test each app has its own in-memory storage."""
        create_app().test_client().post('/api/contacts', json=sample_contact_dict)

        assert create_app().test_client().get('/api/contacts').get_json() == []
