# FastAPI Backend API

A RESTful backend API service built with Python and FastAPI, providing data persistence through SQLite and JWT-based authentication for API security. In production, PostgreSQL would be used instead of SQLite.
 This is to demonstrate the basic technology as a Proof of Concept.

## Language

**API Resource**:
A domain object that can be created, read, updated, or deleted through the API. In this PoC, the primary resource is a **Task** - something to be completed. Resources expose standard CRUD operations via HTTP methods (GET, POST, PUT, DELETE).
_Avoid_: Model, entity, table

**User**:
A person who authenticates to the system via JWT token. Each User belongs to exactly one Team. Regular Users can create and view Tasks within their Team.
_Avoid_: Account, client, session

**Admin**:
A special type of User with elevated privileges. Admins can create Teams and manage Users (create, delete, assign roles). Admins can access data across all Teams.

**Team** (also called **Account**):
An organizational entity that groups Users. All Users in a Team can see and collaborate on the same Tasks. Users belong to exactly one Team.
_Avoid_: Organization, company, subscription

**JWT Token**:
A JSON Web Token used for authentication. Contains a payload with the User ID and Team ID, signed by the server. Used to identify the authenticated User and their Team membership.
_Avoid_: Session token, access key, credential

**Database Model**:
A Python class that defines the structure of data stored in the database. Uses SQLAlchemy for ORM mapping between Python objects and database tables. For this PoC, SQLite is used; in production, PostgreSQL would be used.
_Avoid_: Schema, table definition, class

**Endpoint**:
A URL path that exposes an API operation. Each endpoint handles specific HTTP methods and returns structured responses.
_Avoid_: Route, handler, function

**Request/Response Model**:
A Pydantic model that defines the structure and validation rules for data sent to or received from an API endpoint.
_Avoid_: DTO, data transfer object, schema

**Async/Await**:
Python's native asynchronous programming syntax that allows the API to handle multiple requests concurrently without blocking.
_Avoid_: Non-blocking, concurrency pattern, threading

**OpenAPI Documentation**:
Auto-generated API documentation provided by FastAPI at the `/docs` endpoint. Includes all endpoints, request/response models, and parameter descriptions.
_Avoid_: Swagger docs, API spec, reference_

**CRUD Operations**:
Standard data operations: Create (POST), Read (GET), Update (PUT), Delete (DELETE). Each operation maps to a specific HTTP method.
_Avoid_: Create, retrieve, modify, remove_

**Password Hashing**:
The process of converting user passwords into secure hashes using one-way encryption before storing in the database.
_Avoid_: Password encryption, encoding, obfuscation_

**Admin Setup**:
The process of creating the first Admin user via a special setup script/command. This bootstraps the system with an initial administrator account.
_Avoid_: Initial user creation, first user setup, database seeding
