BEGIN;
CREATE TABLE users (
 user_id integer GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
 username varchar(60) NOT NULL UNIQUE CHECK (length(trim(username)) >= 2),
 email varchar(254) NOT NULL UNIQUE,
 password_hash text NOT NULL,
 birth_year smallint NOT NULL CHECK (birth_year >= 1900 AND birth_year < extract(year FROM current_date)-18),
 role text NOT NULL DEFAULT 'guest' CHECK (role IN ('guest','admin')),
 bio text,
 photo bytea,
 created_at timestamptz NOT NULL DEFAULT now()
);
CREATE UNIQUE INDEX users_name_ci ON users(lower(username));
CREATE UNIQUE INDEX users_email_ci ON users(lower(email));

CREATE TABLE rooms (
 room_id integer GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
 room_number varchar(12) UNIQUE NOT NULL,
 room_type varchar(80) NOT NULL,
 description text NOT NULL,
 price_per_night numeric(12,2) NOT NULL CHECK (price_per_night > 0 AND price_per_night <> 'NaN'),
 capacity integer NOT NULL CHECK (capacity BETWEEN 1 AND 100),
 image_url text NOT NULL,
 status text NOT NULL DEFAULT 'available' CHECK (status IN ('available','maintenance'))
);
CREATE TABLE bookings (
 booking_id integer GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
 user_id integer NOT NULL REFERENCES users ON DELETE RESTRICT,
 room_id integer NOT NULL REFERENCES rooms ON DELETE RESTRICT,
 check_in date NOT NULL,
 check_out date NOT NULL,
 guests integer NOT NULL CHECK (guests BETWEEN 1 AND 100),
 total_price numeric(18,2) NOT NULL CHECK (total_price > 0 AND total_price <> 'NaN'),
 status text NOT NULL DEFAULT 'confirmed' CHECK (status IN ('confirmed','pending','cancelled')),
 created_at timestamptz NOT NULL DEFAULT now(),
 CHECK (check_out > check_in AND isfinite(check_in) AND isfinite(check_out)),
 -- Singleton room ranges allow native GiST without an extension.
 EXCLUDE USING gist (int8range(room_id,room_id,'[]') WITH &&,
                     daterange(check_in,check_out,'[)') WITH &&)
 WHERE (status <> 'cancelled')
);
CREATE TABLE services (
 service_id integer GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
 name varchar(120) NOT NULL UNIQUE,
 description text NOT NULL,
 price numeric(12,2) NOT NULL CHECK (price >= 0 AND price <> 'NaN'),
 available boolean NOT NULL DEFAULT true
);
CREATE TABLE booking_services (
 booking_id integer REFERENCES bookings ON DELETE CASCADE,
 service_id integer REFERENCES services ON DELETE RESTRICT,
 quantity integer NOT NULL CHECK (quantity BETWEEN 1 AND 1000),
 PRIMARY KEY (booking_id,service_id)
);
COMMIT;
