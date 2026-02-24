from fastapi import FastAPI, APIRouter, HTTPException, Depends, status
from fastapi.security import HTTPBearer, HTTPAuthorizationCredentials
from dotenv import load_dotenv
from starlette.middleware.cors import CORSMiddleware
from motor.motor_asyncio import AsyncIOMotorClient
import os
import logging
from pathlib import Path
from pydantic import BaseModel, Field, ConfigDict, EmailStr
from typing import List, Optional, Dict, Any
from datetime import datetime, timezone, timedelta
import bcrypt
import jwt
from collections import defaultdict

ROOT_DIR = Path(__file__).parent
load_dotenv(ROOT_DIR / '.env')

mongo_url = os.environ['MONGO_URL']
client = AsyncIOMotorClient(mongo_url)
db = client[os.environ['DB_NAME']]

app = FastAPI()
api_router = APIRouter(prefix="/api")

SECRET_KEY = os.environ.get('JWT_SECRET_KEY', 'your-secret-key-change-in-production')
ALGORITHM = "HS256"
ACCESS_TOKEN_EXPIRE_MINUTES = 30 * 24 * 60

security = HTTPBearer()

# Models
class UserRegister(BaseModel):
    name: str
    email: EmailStr
    password: str

class UserLogin(BaseModel):
    email: EmailStr
    password: str

class User(BaseModel):
    model_config = ConfigDict(extra="ignore")
    id: str
    name: str
    email: EmailStr
    role: str = "user"
    created_at: str

class TokenResponse(BaseModel):
    access_token: str
    token_type: str = "bearer"
    user: User

class PostCreate(BaseModel):
    title: str
    content: str
    category: str = "general"
    thumbnail: Optional[str] = None

class PostUpdate(BaseModel):
    title: Optional[str] = None
    content: Optional[str] = None
    category: Optional[str] = None
    thumbnail: Optional[str] = None

class Post(BaseModel):
    model_config = ConfigDict(extra="ignore")
    id: str
    title: str
    content: str
    category: str
    thumbnail: Optional[str] = None
    author_id: str
    author_name: str
    views: int = 0
    likes: int = 0
    comments_count: int = 0
    created_at: str

class CommentCreate(BaseModel):
    post_id: str
    comment_text: str

class Comment(BaseModel):
    model_config = ConfigDict(extra="ignore")
    id: str
    post_id: str
    user_id: str
    user_name: str
    comment_text: str
    created_at: str

class AnalyticsOverview(BaseModel):
    total_posts: int
    total_views: int
    total_users: int
    total_comments: int
    posts_growth: float
    views_growth: float
    engagement_rate: float
    users_growth: float

class ChartData(BaseModel):
    label: str
    value: int

class TrafficSource(BaseModel):
    source: str
    value: int

# Helper Functions
def hash_password(password: str) -> str:
    return bcrypt.hashpw(password.encode('utf-8'), bcrypt.gensalt()).decode('utf-8')

def verify_password(plain_password: str, hashed_password: str) -> bool:
    return bcrypt.checkpw(plain_password.encode('utf-8'), hashed_password.encode('utf-8'))

def create_access_token(data: dict) -> str:
    to_encode = data.copy()
    expire = datetime.now(timezone.utc) + timedelta(minutes=ACCESS_TOKEN_EXPIRE_MINUTES)
    to_encode.update({"exp": expire})
    encoded_jwt = jwt.encode(to_encode, SECRET_KEY, algorithm=ALGORITHM)
    return encoded_jwt

async def get_current_user(credentials: HTTPAuthorizationCredentials = Depends(security)):
    try:
        token = credentials.credentials
        payload = jwt.decode(token, SECRET_KEY, algorithms=[ALGORITHM])
        user_id: str = payload.get("sub")
        if user_id is None:
            raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="Invalid token")
        
        user = await db.users.find_one({"id": user_id}, {"_id": 0})
        if user is None:
            raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="User not found")
        return User(**user)
    except jwt.ExpiredSignatureError:
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="Token expired")
    except jwt.InvalidTokenError:
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="Invalid token")

# Auth Routes
@api_router.post("/auth/register", response_model=TokenResponse)
async def register(user_data: UserRegister):
    existing_user = await db.users.find_one({"email": user_data.email}, {"_id": 0})
    if existing_user:
        raise HTTPException(status_code=400, detail="Email already registered")
    
    import uuid
    user_id = str(uuid.uuid4())
    hashed_pw = hash_password(user_data.password)
    
    new_user = {
        "id": user_id,
        "name": user_data.name,
        "email": user_data.email,
        "password": hashed_pw,
        "role": "user",
        "created_at": datetime.now(timezone.utc).isoformat()
    }
    
    await db.users.insert_one(new_user)
    
    access_token = create_access_token(data={"sub": user_id})
    user_response = User(**{k: v for k, v in new_user.items() if k != "password"})
    
    return TokenResponse(access_token=access_token, user=user_response)

@api_router.post("/auth/login", response_model=TokenResponse)
async def login(user_data: UserLogin):
    user = await db.users.find_one({"email": user_data.email}, {"_id": 0})
    if not user or not verify_password(user_data.password, user["password"]):
        raise HTTPException(status_code=401, detail="Invalid email or password")
    
    access_token = create_access_token(data={"sub": user["id"]})
    user_response = User(**{k: v for k, v in user.items() if k != "password"})
    
    return TokenResponse(access_token=access_token, user=user_response)

@api_router.get("/auth/me", response_model=User)
async def get_me(current_user: User = Depends(get_current_user)):
    return current_user

# Posts Routes
@api_router.post("/posts", response_model=Post)
async def create_post(post_data: PostCreate, current_user: User = Depends(get_current_user)):
    import uuid
    post_id = str(uuid.uuid4())
    
    new_post = {
        "id": post_id,
        "title": post_data.title,
        "content": post_data.content,
        "category": post_data.category,
        "thumbnail": post_data.thumbnail,
        "author_id": current_user.id,
        "author_name": current_user.name,
        "views": 0,
        "likes": 0,
        "comments_count": 0,
        "created_at": datetime.now(timezone.utc).isoformat()
    }
    
    await db.posts.insert_one(new_post)
    return Post(**new_post)

@api_router.get("/posts", response_model=List[Post])
async def get_posts(skip: int = 0, limit: int = 10, search: Optional[str] = None, category: Optional[str] = None):
    query = {}
    if search:
        query["$or"] = [
            {"title": {"$regex": search, "$options": "i"}},
            {"content": {"$regex": search, "$options": "i"}}
        ]
    if category and category != "all":
        query["category"] = category
    
    posts = await db.posts.find(query, {"_id": 0}).sort("created_at", -1).skip(skip).limit(limit).to_list(None)
    return [Post(**post) for post in posts]

@api_router.get("/posts/count")
async def get_posts_count(search: Optional[str] = None, category: Optional[str] = None):
    query = {}
    if search:
        query["$or"] = [
            {"title": {"$regex": search, "$options": "i"}},
            {"content": {"$regex": search, "$options": "i"}}
        ]
    if category and category != "all":
        query["category"] = category
    
    count = await db.posts.count_documents(query)
    return {"count": count}

@api_router.get("/posts/{post_id}", response_model=Post)
async def get_post(post_id: str):
    post = await db.posts.find_one({"id": post_id}, {"_id": 0})
    if not post:
        raise HTTPException(status_code=404, detail="Post not found")
    
    await db.posts.update_one({"id": post_id}, {"$inc": {"views": 1}})
    post["views"] = post.get("views", 0) + 1
    
    return Post(**post)

@api_router.put("/posts/{post_id}", response_model=Post)
async def update_post(post_id: str, post_data: PostUpdate, current_user: User = Depends(get_current_user)):
    post = await db.posts.find_one({"id": post_id}, {"_id": 0})
    if not post:
        raise HTTPException(status_code=404, detail="Post not found")
    
    if post["author_id"] != current_user.id:
        raise HTTPException(status_code=403, detail="Not authorized to update this post")
    
    update_data = {k: v for k, v in post_data.model_dump().items() if v is not None}
    if update_data:
        await db.posts.update_one({"id": post_id}, {"$set": update_data})
        post.update(update_data)
    
    return Post(**post)

@api_router.delete("/posts/{post_id}")
async def delete_post(post_id: str, current_user: User = Depends(get_current_user)):
    post = await db.posts.find_one({"id": post_id}, {"_id": 0})
    if not post:
        raise HTTPException(status_code=404, detail="Post not found")
    
    if post["author_id"] != current_user.id:
        raise HTTPException(status_code=403, detail="Not authorized to delete this post")
    
    await db.posts.delete_one({"id": post_id})
    await db.comments.delete_many({"post_id": post_id})
    
    return {"message": "Post deleted successfully"}

@api_router.post("/posts/{post_id}/like")
async def like_post(post_id: str, current_user: User = Depends(get_current_user)):
    post = await db.posts.find_one({"id": post_id}, {"_id": 0})
    if not post:
        raise HTTPException(status_code=404, detail="Post not found")
    
    await db.posts.update_one({"id": post_id}, {"$inc": {"likes": 1}})
    return {"message": "Post liked", "likes": post.get("likes", 0) + 1}

# Comments Routes
@api_router.post("/comments", response_model=Comment)
async def create_comment(comment_data: CommentCreate, current_user: User = Depends(get_current_user)):
    post = await db.posts.find_one({"id": comment_data.post_id}, {"_id": 0})
    if not post:
        raise HTTPException(status_code=404, detail="Post not found")
    
    import uuid
    comment_id = str(uuid.uuid4())
    
    new_comment = {
        "id": comment_id,
        "post_id": comment_data.post_id,
        "user_id": current_user.id,
        "user_name": current_user.name,
        "comment_text": comment_data.comment_text,
        "created_at": datetime.now(timezone.utc).isoformat()
    }
    
    await db.comments.insert_one(new_comment)
    await db.posts.update_one({"id": comment_data.post_id}, {"$inc": {"comments_count": 1}})
    
    return Comment(**new_comment)

@api_router.get("/comments/{post_id}", response_model=List[Comment])
async def get_comments(post_id: str):
    comments = await db.comments.find({"post_id": post_id}, {"_id": 0}).sort("created_at", -1).to_list(None)
    return [Comment(**comment) for comment in comments]

# Analytics Routes
@api_router.get("/analytics/overview", response_model=AnalyticsOverview)
async def get_analytics_overview():
    total_posts = await db.posts.count_documents({})
    total_users = await db.users.count_documents({})
    total_comments = await db.comments.count_documents({})
    
    posts_cursor = db.posts.find({}, {"_id": 0, "views": 1})
    total_views = sum([post.get("views", 0) for post in await posts_cursor.to_list(None)])
    
    now = datetime.now(timezone.utc)
    last_month = now - timedelta(days=30)
    
    posts_last_month = await db.posts.count_documents({"created_at": {"$gte": last_month.isoformat()}})
    users_last_month = await db.users.count_documents({"created_at": {"$gte": last_month.isoformat()}})
    
    posts_growth = (posts_last_month / max(total_posts - posts_last_month, 1)) * 100 if total_posts > 0 else 0
    views_growth = 45.0
    users_growth = (users_last_month / max(total_users - users_last_month, 1)) * 100 if total_users > 0 else 0
    engagement_rate = (total_comments / max(total_posts, 1)) * 100 if total_posts > 0 else 0
    
    return AnalyticsOverview(
        total_posts=total_posts,
        total_views=total_views,
        total_users=total_users,
        total_comments=total_comments,
        posts_growth=round(posts_growth, 1),
        views_growth=round(views_growth, 1),
        engagement_rate=round(engagement_rate, 1),
        users_growth=round(users_growth, 1)
    )

@api_router.get("/analytics/views-per-day", response_model=List[ChartData])
async def get_views_per_day():
    from datetime import timedelta
    
    data = []
    for i in range(6, -1, -1):
        date = datetime.now(timezone.utc) - timedelta(days=i)
        date_str = date.strftime("%Y-%m-%d")
        label = date.strftime("%a")
        
        import random
        value = random.randint(100, 500)
        
        data.append(ChartData(label=label, value=value))
    
    return data

@api_router.get("/analytics/top-posts", response_model=List[Dict[str, Any]])
async def get_top_posts():
    posts = await db.posts.find({}, {"_id": 0, "title": 1, "views": 1}).sort("views", -1).limit(5).to_list(None)
    return [{"title": post.get("title", "Untitled")[:30], "views": post.get("views", 0)} for post in posts]

@api_router.get("/analytics/traffic-sources", response_model=List[TrafficSource])
async def get_traffic_sources():
    return [
        TrafficSource(source="Direct", value=45),
        TrafficSource(source="Social", value=25),
        TrafficSource(source="Referral", value=20),
        TrafficSource(source="Search", value=10)
    ]

app.include_router(api_router)

app.add_middleware(
    CORSMiddleware,
    allow_credentials=True,
    allow_origins=os.environ.get('CORS_ORIGINS', '*').split(','),
    allow_methods=["*"],
    allow_headers=["*"],
)

logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)

@app.on_event("shutdown")
async def shutdown_db_client():
    client.close()