# AI Module Recommender Service

A FastAPI microservice that provides personalized AI module recommendations based on user profiles using content-based filtering with TF-IDF and cosine similarity.

## Features

- **Content-based Recommendations**: Uses TF-IDF vectorization on module titles and descriptions
- **Personalized Matching**: Matches user skills and interests with module content
- **Explainable AI**: Provides "why" explanations for each recommendation
- **RESTful API**: Clean FastAPI endpoints with automatic documentation
- **Docker Support**: Containerized deployment ready

## API Endpoints

### POST /reco
Get personalized module recommendations for a user.

**Request Body:**
```json
{
  "user_id": "u1",
  "top": 5
}
```

**Response:**
```json
{
  "items": [
    {
      "moduleId": "m1",
      "title": "Introduction to Machine Learning",
      "score": 0.8234,
      "why": [
        "Skill overlap: python, machine learning",
        "High content relevance"
      ]
    }
  ]
}
```

### GET /health
Health check endpoint returning service status and data counts.

### GET /modules
Get all available modules (for debugging).

### GET /users
Get all user profiles (for debugging).

## Setup and Installation

### Prerequisites
- Python 3.9+
- pip

### Local Development

1. **Clone and navigate to the project:**
   ```bash
   cd ai-module-recommender
   ```

2. **Install dependencies:**
   ```bash
   pip install -r requirements.txt
   ```

3. **Run the service:**
   ```bash
   python main.py
   ```

   The service will start on `http://localhost:8001`

### Docker Deployment

1. **Build the Docker image:**
   ```bash
   docker build -t ai-recommender .
   ```

2. **Run the container:**
   ```bash
   docker run -p 8001:8001 ai-recommender
   ```

## Testing

Run the test suite using pytest:

```bash
pip install pytest
pytest test_recommender.py -v
```

## Data Structure

### Modules (`/data/modules.json`)
Each module contains:
- `id`: Unique identifier
- `title`: Module title
- `desc`: Detailed description
- `skills`: List of skills covered
- `category`: Module category

### Users (`/data/users.json`)
Each user profile contains:
- `user_id`: Unique user identifier
- `skills`: List of user skills
- `interests`: List of user interests
- `experience_level`: User's experience level

## How It Works

1. **Data Loading**: On startup, the service loads module and user data from JSON files
2. **TF-IDF Vectorization**: Module titles and descriptions are converted to TF-IDF vectors
3. **User Profiling**: User skills and interests are combined into a text representation
4. **Similarity Calculation**: Cosine similarity is computed between user profile and all modules
5. **Ranking**: Modules are ranked by similarity score (descending)
6. **Explanation Generation**: For each recommendation, relevant explanations are generated based on:
   - Skill overlap between user and module
   - Content relevance score
   - Category interest matching

## Integration with Frontend

To integrate with your existing Next.js frontend:

```javascript
// Example API call from Next.js
const getRecommendations = async (userId, top = 5) => {
  try {
    const response = await fetch('http://localhost:8001/reco', {
      method: 'POST',
      headers: {
        'Content-Type': 'application/json',
      },
      body: JSON.stringify({
        user_id: userId,
        top: top
      })
    });
    
    const data = await response.json();
    return data.items;
  } catch (error) {
    console.error('Error fetching recommendations:', error);
    return [];
  }
};
```

## Configuration

- **Port**: Service runs on port 8001 by default
- **TF-IDF Parameters**: 
  - `max_features`: 1000
  - `ngram_range`: (1, 2) for unigrams and bigrams
  - `stop_words`: English stop words removed

## Future Enhancements

- **Vector Embeddings**: Integration with sentence-transformers or spaCy for better semantic understanding
- **Database Integration**: PostgreSQL with pgvector for scalable vector storage
- **FAISS Integration**: Fast similarity search for large-scale deployments
- **User Feedback Loop**: Learning from user interactions to improve recommendations
- **Real-time Updates**: WebSocket support for live recommendation updates

## Troubleshooting

### Common Issues

1. **Port already in use**: Change the port in `main.py` or kill the process using port 8001
2. **Data loading errors**: Ensure `data/` directory exists with valid JSON files
3. **Dependency issues**: Use Python 3.9+ and ensure all requirements are installed

### Logs

The service provides console output for:
- Data loading status
- TF-IDF matrix creation
- Recommendation processing

## License

This project is open source and available under the MIT License.
