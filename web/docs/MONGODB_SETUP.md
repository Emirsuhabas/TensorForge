# MongoDB Setup

## Local MongoDB

Use this URI if MongoDB is running locally:

```env
MONGO_URI=mongodb://127.0.0.1:27017/tensorforge_ai
```

Then restart the backend:

```bash
cd server
npm run dev
```

## MongoDB Atlas

1. Create an Atlas cluster.
2. Create a database user.
3. Allow your IP address in Network Access.
4. Copy the connection string.
5. Paste it into `server/.env` as `MONGO_URI`.

Example shape only:

```env
MONGO_URI=mongodb+srv://<username>:<password>@<cluster-url>/tensorforge_ai
```

Do not commit the real URI.

## Verify Persistence

1. Start backend with configured `MONGO_URI`.
2. Register a user.
3. Create a tensor calculation.
4. Restart backend.
5. Login again and open History/Dashboard.
6. The calculation should still exist.

## Memory Demo Mode

Memory mode is development-only. It is useful when MongoDB is not installed, but data resets when the backend restarts. It is not acceptable for the final production-style demo.
