# InstaKill API Contract

This document defines the HTTP API specification for the InstaKill platform.

## Week 4: GET /feed

Query: required integer `user_id`; integer `limit` 1..50 (default 20);
`strategy` `for_you` (default) or `chronological`.

200 example:
```json
{"user_id":1,"strategy":"for_you","posts":[{"post_id":5,"user_id":4,"content":"example","created_at":"2026-11-08 12:00:00","score":2.7}]}
```

Posts from followed authors exclude own/already liked posts; no follows means
global candidates. Empty pools return `posts: []`. Results are descending score
or descending timestamp; ties use ascending post_id. `score` is present only
for `for_you`. Unknown users return 404 with `detail`; missing/invalid query
parameters return FastAPI 422 with validation details. No CRUD routes are added.

The POST /posts section below is a planned Week 5 contract, not an implemented route.

---

## 1. Create Post Endpoint (`POST /posts`)

### Endpoint Overview
- **HTTP Method:** `POST`
- **Path:** `/posts`
- **Description:** Allows an existing user to create a new post in the application.

### Request Headers
- `Content-Type: application/json`

### Request Body
```json
{
  "user_id": 1,
  "content": "This is a new post on InstaKill."
}
```

### Request Parameters

| Field | Type | Validation | Description |
| :--- | :--- | :--- | :--- |
| `user_id` | Integer | Required, `> 0` | The ID of the user creating the post. |
| `content` | String | Required, `1..280` characters | The text content of the post. |

### Successful Response (`201 Created`)
```json
{
  "id": 42,
  "user_id": 1,
  "content": "This is a new post on InstaKill.",
  "created_at": "2026-10-25T18:00:00Z"
}
```

### Validation & Error Cases

#### 1.1 Validation Error (`422 Unprocessable Entity`)
```json
{
  "detail": [
    {
      "loc": ["body", "content"],
      "msg": "String should have at most 280 characters",
      "type": "string_too_long"
    }
  ]
}
```

#### 1.2 User Not Found (`404 Not Found`)
```json
{
  "detail": "User with ID 1 was not found."
}
```

#### 1.3 Internal Server Error (`500 Internal Server Error`)
```json
{
  "detail": "An unexpected error occurred while processing the request."
}
```

---

## 2. Semantic Search Endpoint (`GET /search`)

### Endpoint Overview
- **HTTP Method:** `GET`
- **Path:** `/search`
- **Description:** Searches existing seeded posts semantically using dense vector representations (`all-MiniLM-L6-v2`) and custom NumPy cosine similarity.

### Request Query Parameters

| Parameter | Type | Required | Default | Validation | Description |
| :--- | :--- | :--- | :--- | :--- | :--- |
| `q` | String | **Yes** | — | Non-empty, non-whitespace | Natural language search query. |
| `limit` | Integer | No | `10` | Range: `1..20` | Maximum number of results to return. |

#### Example Request
```http
GET /search?q=cheap%20dinner&limit=5 HTTP/1.1
Host: 127.0.0.1:8000
```

### Successful Response (`200 OK`)
Returns the original query string and a list of matching posts ordered by descending similarity score. Ties are broken deterministically using ascending `post_id`.

```json
{
  "query": "cheap dinner",
  "results": [
    {
      "post_id": 2,
      "user_id": 1,
      "content": "Looking for an affordable place to eat dinner tonight.",
      "score": 0.8245
    },
    {
      "post_id": 5,
      "user_id": 3,
      "content": "A budget-friendly restaurant opened near the station.",
      "score": 0.7612
    }
  ]
}
```

### Validation & Error Cases

#### 2.1 Empty Query (`400 Bad Request`)
Returned when parameter `q` is missing, empty, or contains only whitespace characters.

```json
{
  "detail": "Query parameter 'q' cannot be empty or whitespace."
}
```

#### 2.2 Invalid Limit Parameter (`422 Unprocessable Entity`)
Returned when `limit` is lower than 1 or greater than 20.

```json
{
  "detail": [
    {
      "type": "less_than_equal",
      "loc": ["query", "limit"],
      "msg": "Input should be less than or equal to 20",
      "input": 50
    }
  ]
}
```
