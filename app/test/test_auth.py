from app.api.deps import get_db,get_current_user
from app.test.conftest import *
from app.main import app
from starlette import status

app.dependency_overrides[get_db] = override_get_db
app.dependency_overrides[get_current_user] = override_get_current_user

def test_register_user(test_user):
    request_data = {"email":"users@gmail.com",
                    "password":"fakehash"}
    response = Client.post("/auth/register",json=request_data)
    assert response.status_code == status.HTTP_201_CREATED
    db = TestingSessionLocal()
    user = db.query(Users).filter(Users.email == request_data["email"]).first()
    assert user is not None
    assert user.email == request_data["email"]
    assert bcrypt_context.verify(request_data["password"],user.hashed_password)
    assert user.is_active is True

def test_failed_register_user(test_user):
    user = Users(email="duplicateuser@gmail.com",
                 hashed_password=bcrypt_context.hash("bhawish123"),
                 is_active=True)
    db = TestingSessionLocal()
    db.add(user)
    db.commit()
    request_data = {"email":"duplicateuser@gmail.com",
                    "password": "bhawish123"}
    response = Client.post("/auth/register",json=request_data)
    assert response.status_code == status.HTTP_400_BAD_REQUEST
    assert response.json()["detail"] == "user with this email already exists"


def test_login_for_authentication(test_user):
    user = Users(email="user@gmail.com",
                 hashed_password=bcrypt_context.hash("random123"),
                 is_active=True)
    db = TestingSessionLocal()
    db.add(user)
    db.commit()

    response = Client.post("/auth/login",data={"username":"user@gmail.com",
                                                "password":"random123"})
    assert response.status_code == status.HTTP_201_CREATED
    assert "access_token" in response.json()
    assert response.json()["token_type"] == "bearer"

def test_login_for_wrong_email(test_user):
        user = Users(email="usersss@gmail.com",
                     hashed_password=bcrypt_context.hash("crashout"),
                     is_active=True)
        db = TestingSessionLocal()
        db.add(user)
        db.commit()

        response = Client.post("/auth/login", data={"username": "user1@gmail.com",
                                                    "password": "crashout"})
        assert response.status_code == status.HTTP_401_UNAUTHORIZED
        assert response.json()["detail"] == "could not validate user."


def test_login_for_wrong_password(test_user):
    user = Users(email="userss@gmail.com",
                 hashed_password=bcrypt_context.hash("somebody"),
                 is_active=True)
    db = TestingSessionLocal()
    db.add(user)
    db.commit()

    response = Client.post("/auth/login", data={"username": "userss@gmail.com",
                                                "password": "somebody1"})
    assert response.status_code == status.HTTP_401_UNAUTHORIZED
    assert response.json()["detail"] == "password does not match"















