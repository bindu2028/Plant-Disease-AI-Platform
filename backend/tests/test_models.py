# Tests for database models

import pytest
from models.user import User, PredictionHistory


class TestUserModel:
    """Tests for the User model."""

    def test_create_user(self, db):
        """Test creating a new user."""
        user = User(
            username='newuser',
            email='new@example.com',
            full_name='New User'
        )
        user.set_password('Password123')
        db.session.add(user)
        db.session.commit()

        assert user.id is not None
        assert user.username == 'newuser'
        assert user.email == 'new@example.com'
        assert user.full_name == 'New User'
        assert user.is_active is True
        assert user.is_admin is False

    def test_password_hashing(self, db):
        """Test password hashing and verification."""
        user = User(username='hashtest', email='hash@test.com')
        user.set_password('SecurePass123')

        assert user.password_hash is not None
        assert user.password_hash != 'SecurePass123'
        assert user.check_password('SecurePass123') is True
        assert user.check_password('WrongPassword') is False

    def test_user_to_dict(self, sample_user):
        """Test user serialization."""
        data = sample_user.to_dict()

        assert 'id' in data
        assert data['username'] == 'testuser'
        assert data['email'] == 'test@example.com'
        assert 'password_hash' not in data
        assert 'is_active' in data
        assert 'created_at' in data

    def test_user_repr(self, sample_user):
        """Test user string representation."""
        assert 'testuser' in repr(sample_user)

    def test_unique_username(self, db, sample_user):
        """Test username uniqueness constraint."""
        duplicate = User(
            username='testuser',
            email='other@example.com'
        )
        duplicate.set_password('Pass1234')
        db.session.add(duplicate)

        with pytest.raises(Exception):
            db.session.commit()

    def test_unique_email(self, db, sample_user):
        """Test email uniqueness constraint."""
        db.session.rollback()
        duplicate = User(
            username='otheruser',
            email='test@example.com'
        )
        duplicate.set_password('Pass1234')
        db.session.add(duplicate)

        with pytest.raises(Exception):
            db.session.commit()


class TestPredictionHistoryModel:
    """Tests for the PredictionHistory model."""

    def test_create_prediction(self, db, sample_user):
        """Test creating a prediction history entry."""
        prediction = PredictionHistory(
            user_id=sample_user.id,
            prediction_type='disease',
            predicted_class='Healthy',
            confidence=0.98,
            status='completed'
        )
        db.session.add(prediction)
        db.session.commit()

        assert prediction.id is not None
        assert prediction.prediction_type == 'disease'
        assert prediction.confidence == 0.98

    def test_prediction_to_dict(self, sample_prediction):
        """Test prediction serialization."""
        data = sample_prediction.to_dict()

        assert 'id' in data
        assert data['prediction_type'] == 'disease'
        assert data['predicted_class'] == 'Bacteria'
        assert data['confidence'] == 0.95
        assert data['status'] == 'completed'
        assert 'created_at' in data

    def test_prediction_user_relationship(self, sample_prediction, sample_user):
        """Test prediction-user relationship."""
        assert sample_prediction.user_id == sample_user.id
        assert sample_prediction in sample_user.predictions.all()

    def test_compound_prediction(self, db, sample_user):
        """Test creating a compound prediction."""
        prediction = PredictionHistory(
            user_id=sample_user.id,
            prediction_type='compound',
            predicted_class='Alkaloid',
            confidence=0.87,
            all_predictions={'Alkaloid': 0.87, 'Terpenoid': 0.10, 'Flavonoid': 0.03},
            status='completed'
        )
        db.session.add(prediction)
        db.session.commit()

        assert prediction.prediction_type == 'compound'
        assert prediction.all_predictions is not None

    def test_prediction_status_values(self, db, sample_user):
        """Test different prediction statuses."""
        for status in ['pending', 'processing', 'completed', 'failed']:
            pred = PredictionHistory(
                user_id=sample_user.id,
                prediction_type='disease',
                predicted_class='Test',
                confidence=0.5,
                status=status
            )
            db.session.add(pred)
        db.session.commit()

        preds = PredictionHistory.query.filter_by(user_id=sample_user.id).all()
        statuses = {p.status for p in preds}
        assert 'pending' in statuses
        assert 'completed' in statuses
