# User & Prediction models backed by MongoDB (pymongo)

from werkzeug.security import generate_password_hash, check_password_hash
from datetime import datetime
from bson import ObjectId
from pymongo import MongoClient

# ---- MongoDB connection (initialised in init_db) ----
_client = None
_db = None


def init_db(app):
    """Initialise the MongoDB connection from Flask app config."""
    global _client, _db
    mongo_uri = app.config.get('MONGO_URI', 'mongodb://localhost:27017')
    db_name = app.config.get('MONGO_DB_NAME', 'plant_disease')
    _client = MongoClient(mongo_uri)
    _db = _client[db_name]
    # Create indexes
    _db.users.create_index('username', unique=True)
    _db.users.create_index('email', unique=True)
    _db.predictions.create_index('user_id')
    _db.predictions.create_index([('created_at', -1)])


def get_db():
    """Return the database handle."""
    return _db


def _id_str(doc):
    """Convert ObjectId to string in a document."""
    if doc and '_id' in doc:
        doc['id'] = str(doc['_id'])
    return doc


# ---------- User helpers ----------

class User:
    """Thin wrapper around a MongoDB users document."""

    def __init__(self, doc):
        self._doc = doc

    # --- class-level query helpers (replace SQLAlchemy query API) ---

    @staticmethod
    def find_by_id(user_id):
        doc = get_db().users.find_one({'_id': ObjectId(user_id)})
        return User(doc) if doc else None

    @staticmethod
    def find_by_username(username):
        doc = get_db().users.find_one({'username': username})
        return User(doc) if doc else None

    @staticmethod
    def find_by_email(email):
        doc = get_db().users.find_one({'email': email})
        return User(doc) if doc else None

    @staticmethod
    def find_by_identifier(identifier):
        """Find user by username OR email."""
        doc = get_db().users.find_one({
            '$or': [{'username': identifier}, {'email': identifier}]
        })
        return User(doc) if doc else None

    @staticmethod
    def create(username, email, password, full_name=''):
        now = datetime.utcnow()
        doc = {
            'username': username,
            'email': email,
            'password_hash': generate_password_hash(password),
            'full_name': full_name,
            'is_active': True,
            'is_admin': False,
            'created_at': now,
            'updated_at': now,
            'last_login': None,
        }
        result = get_db().users.insert_one(doc)
        doc['_id'] = result.inserted_id
        return User(doc)

    # --- instance helpers ---

    @property
    def id(self):
        return str(self._doc['_id'])

    def __getattr__(self, name):
        if name.startswith('_'):
            raise AttributeError(name)
        return self._doc.get(name)

    def check_password(self, password):
        return check_password_hash(self._doc['password_hash'], password)

    def set_password(self, password):
        get_db().users.update_one(
            {'_id': self._doc['_id']},
            {'$set': {'password_hash': generate_password_hash(password),
                      'updated_at': datetime.utcnow()}}
        )

    def update(self, **fields):
        fields['updated_at'] = datetime.utcnow()
        get_db().users.update_one({'_id': self._doc['_id']}, {'$set': fields})
        self._doc.update(fields)

    def to_dict(self):
        return {
            'id': self.id,
            'username': self._doc.get('username'),
            'email': self._doc.get('email'),
            'full_name': self._doc.get('full_name', ''),
            'is_active': self._doc.get('is_active', True),
            'is_admin': self._doc.get('is_admin', False),
            'created_at': self._doc['created_at'].isoformat() if self._doc.get('created_at') else None,
            'last_login': self._doc['last_login'].isoformat() if self._doc.get('last_login') else None,
        }


# ---------- PredictionHistory helpers ----------

class PredictionHistory:
    """Thin wrapper around a MongoDB predictions document."""

    def __init__(self, doc):
        self._doc = doc

    @staticmethod
    def create(user_id, image_filename, prediction_type, predicted_class,
               confidence, all_predictions=None, task_id=None, status='completed',
               severity='none', treatment=None, is_healthy=False, note='', category=''):
        doc = {
            'user_id': str(user_id),
            'image_filename': image_filename,
            'prediction_type': prediction_type,
            'predicted_class': predicted_class,
            'confidence': confidence,
            'all_predictions': all_predictions or {},
            'severity': severity,
            'treatment': treatment or [],
            'is_healthy': is_healthy,
            'note': note,
            'category': category,
            'task_id': task_id,
            'status': status,
            'created_at': datetime.utcnow(),
        }
        result = get_db().predictions.insert_one(doc)
        doc['_id'] = result.inserted_id
        return PredictionHistory(doc)

    @staticmethod
    def find_by_id(prediction_id, user_id=None):
        query = {'_id': ObjectId(prediction_id)}
        if user_id is not None:
            query['user_id'] = str(user_id)
        doc = get_db().predictions.find_one(query)
        return PredictionHistory(doc) if doc else None

    @staticmethod
    def find_by_user(user_id, prediction_type=None, page=1, per_page=10):
        query = {'user_id': str(user_id)}
        if prediction_type:
            query['prediction_type'] = prediction_type
        total = get_db().predictions.count_documents(query)
        skip = (page - 1) * per_page
        cursor = (get_db().predictions
                  .find(query)
                  .sort('created_at', -1)
                  .skip(skip)
                  .limit(per_page))
        items = [PredictionHistory(d) for d in cursor]
        pages = (total + per_page - 1) // per_page
        return items, total, pages

    @property
    def id(self):
        return str(self._doc['_id'])

    def __getattr__(self, name):
        if name.startswith('_'):
            raise AttributeError(name)
        return self._doc.get(name)

    def to_dict(self):
        return {
            'id': self.id,
            'prediction_type': self._doc.get('prediction_type'),
            'predicted_class': self._doc.get('predicted_class'),
            'confidence': self._doc.get('confidence'),
            'all_predictions': self._doc.get('all_predictions', {}),
            'severity': self._doc.get('severity', 'none'),
            'treatment': self._doc.get('treatment', []),
            'is_healthy': self._doc.get('is_healthy', False),
            'note': self._doc.get('note', ''),
            'category': self._doc.get('category', ''),
            'image_filename': self._doc.get('image_filename'),
            'status': self._doc.get('status'),
            'created_at': self._doc['created_at'].isoformat() if self._doc.get('created_at') else None,
        }
