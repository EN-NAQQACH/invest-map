-- Initialisation unique sur une base sans schéma investmap.
-- Attribuer le mot de passe du rôle séparément, hors du dépôt.
CREATE ROLE investmap_api LOGIN NOINHERIT;
CREATE SCHEMA investmap;
REVOKE ALL ON SCHEMA investmap FROM PUBLIC, anon, authenticated;
GRANT USAGE ON SCHEMA investmap TO investmap_api;
CREATE EXTENSION IF NOT EXISTS vector WITH SCHEMA extensions;
SET LOCAL search_path TO investmap, extensions;


CREATE TABLE audit_logs (
	id VARCHAR NOT NULL,
	actor_id VARCHAR,
	action VARCHAR NOT NULL,
	entity_type VARCHAR NOT NULL,
	entity_id VARCHAR NOT NULL,
	details_json TEXT,
	created_at TIMESTAMP WITHOUT TIME ZONE,
	PRIMARY KEY (id)
);

CREATE TABLE users (
	id VARCHAR NOT NULL,
	email VARCHAR NOT NULL,
	full_name VARCHAR NOT NULL,
	role VARCHAR NOT NULL,
	investor_status VARCHAR,
	organization VARCHAR,
	bio VARCHAR,
	is_mre BOOLEAN,
	created_at TIMESTAMP WITHOUT TIME ZONE,
	PRIMARY KEY (id)
);

CREATE UNIQUE INDEX ix_users_email ON users (email);

CREATE TABLE projects (
	id VARCHAR NOT NULL,
	title VARCHAR NOT NULL,
	slug VARCHAR,
	sector VARCHAR NOT NULL,
	region VARCHAR NOT NULL,
	city VARCHAR,
	stage VARCHAR NOT NULL,
	target_amount_dh FLOAT NOT NULL,
	image_url VARCHAR,
	reliability_score VARCHAR,
	cri_label VARCHAR,
	status VARCHAR NOT NULL,
	current_version_id VARCHAR,
	owner_id VARCHAR NOT NULL,
	created_at TIMESTAMP WITHOUT TIME ZONE,
	updated_at TIMESTAMP WITHOUT TIME ZONE,
	PRIMARY KEY (id),
	FOREIGN KEY(owner_id) REFERENCES users (id)
);

CREATE INDEX ix_projects_region ON projects (region);

CREATE INDEX ix_projects_sector ON projects (sector);

CREATE UNIQUE INDEX ix_projects_slug ON projects (slug);

CREATE INDEX ix_projects_title ON projects (title);

CREATE TABLE contact_requests (
	id VARCHAR NOT NULL,
	project_id VARCHAR NOT NULL,
	investor_id VARCHAR NOT NULL,
	message TEXT NOT NULL,
	status VARCHAR,
	response_message TEXT,
	created_at TIMESTAMP WITHOUT TIME ZONE,
	updated_at TIMESTAMP WITHOUT TIME ZONE,
	PRIMARY KEY (id),
	FOREIGN KEY(project_id) REFERENCES projects (id),
	FOREIGN KEY(investor_id) REFERENCES users (id)
);

CREATE TABLE documents (
	id VARCHAR NOT NULL,
	project_id VARCHAR NOT NULL,
	version_id VARCHAR,
	file_name VARCHAR NOT NULL,
	file_path VARCHAR NOT NULL,
	file_size_bytes INTEGER NOT NULL,
	mime_type VARCHAR,
	page_count INTEGER,
	processing_status VARCHAR,
	processing_error TEXT,
	extracted_text_by_page TEXT,
	created_at TIMESTAMP WITHOUT TIME ZONE,
	updated_at TIMESTAMP WITHOUT TIME ZONE,
	PRIMARY KEY (id),
	FOREIGN KEY(project_id) REFERENCES projects (id)
);

CREATE TABLE investor_authorizations (
	id VARCHAR NOT NULL,
	investor_id VARCHAR NOT NULL,
	project_id VARCHAR NOT NULL,
	status VARCHAR,
	granted_by VARCHAR,
	notes TEXT,
	created_at TIMESTAMP WITHOUT TIME ZONE,
	PRIMARY KEY (id),
	FOREIGN KEY(investor_id) REFERENCES users (id),
	FOREIGN KEY(project_id) REFERENCES projects (id),
	FOREIGN KEY(granted_by) REFERENCES users (id)
);

CREATE TABLE project_versions (
	id VARCHAR NOT NULL,
	project_id VARCHAR NOT NULL,
	version_number INTEGER NOT NULL,
	summary TEXT,
	detailed_description TEXT,
	team_description TEXT,
	target_amount_dh FLOAT NOT NULL,
	stage VARCHAR,
	currency VARCHAR,
	extracted_facts TEXT,
	missing_fields TEXT,
	clarification_questions TEXT,
	status VARCHAR NOT NULL,
	admin_notes TEXT,
	created_at TIMESTAMP WITHOUT TIME ZONE,
	validated_at TIMESTAMP WITHOUT TIME ZONE,
	PRIMARY KEY (id),
	FOREIGN KEY(project_id) REFERENCES projects (id)
);

CREATE TABLE reels (
	id VARCHAR NOT NULL,
	project_id VARCHAR NOT NULL,
	owner_id VARCHAR NOT NULL,
	title VARCHAR NOT NULL,
	video_path VARCHAR NOT NULL,
	thumbnail_path VARCHAR,
	file_size_bytes INTEGER NOT NULL,
	duration_seconds FLOAT NOT NULL,
	width INTEGER,
	height INTEGER,
	is_vertical BOOLEAN,
	transcript TEXT,
	subtitles_vtt TEXT,
	status VARCHAR,
	admin_notes TEXT,
	created_at TIMESTAMP WITHOUT TIME ZONE,
	updated_at TIMESTAMP WITHOUT TIME ZONE,
	PRIMARY KEY (id),
	FOREIGN KEY(project_id) REFERENCES projects (id),
	FOREIGN KEY(owner_id) REFERENCES users (id)
);

CREATE TABLE passages (
	id VARCHAR NOT NULL,
	project_id VARCHAR NOT NULL,
	version_id VARCHAR NOT NULL,
	document_id VARCHAR NOT NULL,
	page_number INTEGER NOT NULL,
	section_title VARCHAR,
	content TEXT NOT NULL,
	embedding_json TEXT,
	created_at TIMESTAMP WITHOUT TIME ZONE,
	PRIMARY KEY (id),
	FOREIGN KEY(project_id) REFERENCES projects (id),
	FOREIGN KEY(version_id) REFERENCES project_versions (id),
	FOREIGN KEY(document_id) REFERENCES documents (id)
);

ALTER TABLE investmap.users ADD COLUMN auth_id uuid UNIQUE REFERENCES auth.users(id) ON DELETE SET NULL;
ALTER TABLE investmap.passages ADD COLUMN embedding extensions.vector;
CREATE INDEX passages_version_idx ON investmap.passages (project_id, version_id);
CREATE INDEX documents_version_idx ON investmap.documents (project_id, version_id);
REVOKE ALL ON ALL TABLES IN SCHEMA investmap FROM PUBLIC, anon, authenticated;
GRANT SELECT, INSERT, UPDATE, DELETE ON ALL TABLES IN SCHEMA investmap TO investmap_api;
DO $$
DECLARE t text;
BEGIN
  FOR t IN SELECT tablename FROM pg_tables WHERE schemaname = 'investmap' LOOP
    EXECUTE format('ALTER TABLE investmap.%I ENABLE ROW LEVEL SECURITY', t);
    EXECUTE format('CREATE POLICY backend_only ON investmap.%I FOR ALL TO investmap_api USING (true) WITH CHECK (true)', t);
  END LOOP;
END $$;
