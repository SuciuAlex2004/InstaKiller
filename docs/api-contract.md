# API Contract: Create Post Endpoint

## Endpoint Overview

* **HTTP Method:** `POST`
* **Path:** `/posts`
* **Description:** Allows an existing user to create a new post in the application.

---

## 1. Request

* **Headers:**
  * `Content-Type: application/json`

* **Body JSON:**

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
| `content` | String | Required, `1..280` characters | The text content of the post. Cannot be empty or exceed 280 characters. |

---

## 2. Successful Response

* **HTTP Status:** `201 Created`
* **Body JSON:**

```json
{
  "id": 42,
  "user_id": 1,
  "content": "This is a new post on InstaKill.",
  "created_at": "2026-10-25T18:00:00Z"
}
```

---

## 3. Expected Validation & Error Cases

### 3.1. Validation Error (422 Unprocessable Entity)

Triggered when the request body JSON is invalid, required fields are missing, or the content string violates length constraints.

* **HTTP Status:** `422 Unprocessable Entity`
* **Body JSON:**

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

### 3.2. User Not Found (404 Not Found)

Triggered when the specified `user_id` does not exist in the database.

* **HTTP Status:** `404 Not Found`
* **Body JSON:**

```json
{
  "detail": "User with ID 1 was not found."
}
```

### 3.3. Internal Server Error (500 Internal Server Error)

Triggered during unexpected failures on the application or database level.

* **HTTP Status:** `500 Internal Server Error`
* **Body JSON:**

```json
{
  "detail": "An unexpected error occurred while processing the request."
}
```