CREATE TABLE users (
	id INTEGER NOT NULL, 
	username VARCHAR(80) NOT NULL, 
	email VARCHAR(120) NOT NULL, 
	password_hash VARCHAR(255) NOT NULL, 
	totp_secret VARCHAR(32) NOT NULL, 
	is_mfa_enabled BOOLEAN, 
	created_at DATETIME, 
	last_login DATETIME, 
	login_attempts INTEGER, 
	PRIMARY KEY (id), 
	UNIQUE (email)
);
CREATE UNIQUE INDEX ix_users_username ON users (username);
CREATE TABLE login_logs (
	id INTEGER NOT NULL, 
	user_id INTEGER NOT NULL, 
	ip_address VARCHAR(45), 
	user_agent VARCHAR(255), 
	status VARCHAR(20), 
	timestamp DATETIME, 
	PRIMARY KEY (id), 
	FOREIGN KEY(user_id) REFERENCES users (id)
);
