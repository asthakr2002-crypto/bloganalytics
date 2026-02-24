# BlogInsight Pro

A comprehensive blog analytics web application built with React, FastAPI, and MongoDB. Track your blog performance with beautiful, real-time analytics and intuitive post management.

## Features

### 📊 Analytics Dashboard
- Real-time view counter
- Stats cards for posts, views, users, and comments
- Interactive charts (Line, Bar, Pie)
- Traffic source breakdown
- Growth metrics with percentage indicators

### 📝 Posts Management
- Create, read, update, and delete blog posts
- Search functionality
- Category filtering
- Pagination support
- View counts and engagement metrics

### 📈 Detailed Analytics
- Real-time view tracking with live updates
- Monthly traffic visualization
- Engagement rate monitoring
- Most engaging post insights

### 🎨 Modern UI/UX
- Swiss Utility design aesthetic
- Dark/Light mode toggle
- Fully responsive layout
- Smooth animations and transitions
- Professional dashboard components

### 🔐 Authentication
- JWT-based authentication
- Secure user registration and login
- Protected routes
- Session persistence

## Tech Stack

**Frontend:**
- React 19
- React Router v7
- Chart.js for visualizations
- Shadcn UI components
- Tailwind CSS
- Axios for API calls

**Backend:**
- FastAPI
- Motor (async MongoDB driver)
- JWT authentication
- Bcrypt password hashing
- Pydantic models

**Database:**
- MongoDB

## Getting Started

### Prerequisites
- Node.js 16+ and Yarn
- Python 3.11+
- MongoDB running locally

### Installation

1. **Backend Setup:**
```bash
cd backend
pip install -r requirements.txt
```

2. **Frontend Setup:**
```bash
cd frontend
yarn install
```

### Environment Variables

**Backend (.env):**
```
MONGO_URL=mongodb://localhost:27017
DB_NAME=bloginsight_db
CORS_ORIGINS=*
JWT_SECRET_KEY=your-secret-key-change-in-production
```

**Frontend (.env):**
```
REACT_APP_BACKEND_URL=http://localhost:8001
```

### Running the Application

The application uses Supervisor for process management and is already configured to run both frontend and backend services.

**Services are managed with:**
```bash
# Check status
sudo supervisorctl status

# Restart services
sudo supervisorctl restart backend frontend
```

**Backend runs on:** `http://localhost:8001`  
**Frontend runs on:** `http://localhost:3000`

## API Endpoints

### Authentication
- `POST /api/auth/register` - Register new user
- `POST /api/auth/login` - Login user
- `GET /api/auth/me` - Get current user

### Posts
- `GET /api/posts` - Get all posts (with pagination, search, filter)
- `GET /api/posts/count` - Get total posts count
- `GET /api/posts/{id}` - Get single post (auto-increments views)
- `POST /api/posts` - Create new post
- `PUT /api/posts/{id}` - Update post
- `DELETE /api/posts/{id}` - Delete post
- `POST /api/posts/{id}/like` - Like a post

### Comments
- `POST /api/comments` - Create comment
- `GET /api/comments/{post_id}` - Get post comments

### Analytics
- `GET /api/analytics/overview` - Get dashboard overview
- `GET /api/analytics/views-per-day` - Get 7-day views data
- `GET /api/analytics/top-posts` - Get top 5 posts by views
- `GET /api/analytics/traffic-sources` - Get traffic source breakdown

## Database Schema

### Users Collection
```javascript
{
  id: string,
  name: string,
  email: string,
  password: string (hashed),
  role: string,
  created_at: ISO datetime
}
```

### Posts Collection
```javascript
{
  id: string,
  title: string,
  content: string,
  category: string,
  thumbnail: string (optional),
  author_id: string,
  author_name: string,
  views: number,
  likes: number,
  comments_count: number,
  created_at: ISO datetime
}
```

### Comments Collection
```javascript
{
  id: string,
  post_id: string,
  user_id: string,
  user_name: string,
  comment_text: string,
  created_at: ISO datetime
}
```

## Features in Detail

### Dashboard
The dashboard provides a comprehensive overview of your blog's performance with:
- Four key metric cards showing total posts, views, users, and comments
- Growth indicators with percentage changes
- Line chart showing views over the last 7 days
- Pie chart breaking down traffic sources
- Bar chart displaying your top 5 performing posts

### Posts Management
Full CRUD functionality for blog posts:
- Create posts with title, content, category, and thumbnail
- Edit existing posts
- Delete posts with confirmation
- Search posts by title or content
- Filter by category
- Paginated table view with 10 posts per page
- Real-time view counting when posts are accessed

### Analytics Page
Deep dive into your blog metrics:
- Real-time view counter with live updates every 3 seconds
- Monthly traffic trends
- Engagement rate calculation
- Most engaging post highlights

### Design System
Built with a Swiss Utility aesthetic featuring:
- Manrope font for headings
- Public Sans for body text
- High contrast color scheme
- Professional data visualization
- Smooth micro-interactions
- Glassmorphism effects

## Production Deployment

The application is production-ready with:
- Environment variable configuration
- JWT token authentication
- CORS middleware
- Password hashing with bcrypt
- Error handling and validation
- Responsive design for all devices

## Development

### Adding New Features
1. Backend: Add endpoints in `/app/backend/server.py`
2. Frontend: Create components in `/app/frontend/src/components`
3. Add pages in `/app/frontend/src/pages`
4. Update routes in `/app/frontend/src/App.js`

### Testing
Use the provided test credentials:
- Email: `test@example.com`
- Password: `password123`

## License

MIT License

## Credits

Built with Emergent AI Platform
