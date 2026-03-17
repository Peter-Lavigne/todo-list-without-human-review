-- Dev/test credentials. Not for production use.
CREATE DATABASE todos;
CREATE ROLE todo_app WITH LOGIN PASSWORD 'app_password';
GRANT CONNECT ON DATABASE todos TO todo_app;
\connect todos
CREATE TABLE todos (
    id          SERIAL PRIMARY KEY,
    description TEXT NOT NULL
);
GRANT SELECT, INSERT, UPDATE, DELETE ON TABLE todos TO todo_app;
GRANT USAGE, SELECT ON SEQUENCE todos_id_seq TO todo_app;
