from datetime import date, datetime, timedelta

MOVIES = [
    ('Oppenheimer', 'A brilliant physicist confronts the weight of building the first atomic weapon.', 'Drama', 'English', 180, '2023-07-21', 'ptpr0kGAckfQkJeJIt8st5dglvd.jpg'),
    ('Dune: Part Two', 'Paul Atreides unites with Chani and the Fremen as the fate of Arrakis unfolds.', 'Science Fiction', 'English', 166, '2024-03-01', '1pdfLvkbY9ohJlCjQH2CZjjYVvJ.jpg'),
    ('Spider-Man: Across the Spider-Verse', 'Miles Morales swings into a multiverse of extraordinary Spider-people.', 'Animation', 'English', 140, '2023-06-02', '8Vt6mWEReuy4Of61Lnj5Xj704m8.jpg'),
    ('The Batman', 'A young Batman investigates a trail of clues through Gotham City.', 'Crime', 'English', 176, '2022-03-04', '74xTEgt7R36Fpooo50r9T25onhq.jpg'),
    ('Interstellar', 'Explorers travel beyond this galaxy in search of a home for humanity.', 'Science Fiction', 'English', 169, '2014-11-07', 'gEU2QniE6E77NI6lCU6MxlNBvIx.jpg'),
    ('Inside Out 2', 'Riley enters her teenage years with a whole new set of emotions.', 'Animation', 'English', 96, '2024-06-14', 'vpnVM9B6NMmQpWeZvzLvDESb2QY.jpg'),
    ('Barbie', 'Barbie and Ken discover the real world beyond Barbie Land.', 'Comedy', 'English', 114, '2023-07-21', 'iuFNMS8U5cb6xfzi51Dbkovj7vM.jpg'),
    ('The Super Mario Bros. Movie', 'Mario and friends embark on an adventure across the Mushroom Kingdom.', 'Adventure', 'English', 92, '2023-04-05', 'qNBAXBIQlnOThrVvA6mA2B5ggV6.jpg'),
    ('Inception', 'A skilled team enters dreams to attempt an impossible idea theft.', 'Science Fiction', 'English', 148, '2010-07-16', '9gk7adHYeDvHkCSEqAvQNLV5Uge.jpg'),
    ('The Dark Knight', 'Batman faces a dangerous criminal who throws Gotham into chaos.', 'Action', 'English', 152, '2008-07-18', 'qJ2tW6WMUDux911r6m7haRef0WH.jpg'),
    ('Avengers: Endgame', 'The Avengers make one final attempt to restore what was lost.', 'Action', 'English', 181, '2019-04-26', 'or06FN3Dka5tukK1e9sl16pB3iy.jpg'),
    ('Coco', 'A young musician follows a family mystery into the Land of the Dead.', 'Animation', 'English', 105, '2017-11-22', 'gGEsBPAijhVUFoiNpgZXqRVWJt2.jpg'),
    ('Top Gun: Maverick', 'Maverick trains a new generation of pilots for a demanding mission.', 'Action', 'English', 131, '2022-05-27', '62HCnUTziyWcpDaBO2i1DX17ljH.jpg'),
    ('Guardians of the Galaxy Vol. 3', 'The Guardians take on a mission that could change their family forever.', 'Adventure', 'English', 150, '2023-05-05', 'r2J02Z2OpNTctfOSN1Ydgii51I3.jpg'),
    ('Joker', 'A struggling comedian descends into a darker life in Gotham.', 'Drama', 'English', 122, '2019-10-04', 'udDclJoHjfjb8Ekgsd4FDteOkCU.jpg'),
    ('Frozen II', 'Anna and Elsa journey beyond Arendelle to uncover an old mystery.', 'Animation', 'English', 103, '2019-11-22', 'mINJaa34MtknCYl5AjtNJzWj8cD.jpg'),
    ('F1', 'A veteran driver returns to mentor a rising racer and help a struggling Formula 1 team.', 'Action', 'English', 156, '2025-06-25', '9PXZIUsSDh4alB80jheWX4fhZmy.jpg'),
    ('Zootopia 2', 'Detectives Judy Hopps and Nick Wilde follow a mystery that turns their city upside down.', 'Animation', 'English', 108, '2025-11-28', 'LrMBxFwnsMgXTnaWqHYinn3vDN.jpg'),
]
POSTER = 'https://image.tmdb.org/t/p/w500/'
THEATRES = [
    ('Galaxy Cinemas', 'Bengaluru', '12 MG Road, Bengaluru'),
    ('CineVista', 'Mysuru', '44 Nazarbad, Mysuru'),
    ('Starlight Multiplex', 'Bengaluru', '28 Indiranagar, Bengaluru'),
]
SCREENS = [('Galaxy Cinemas', 'Screen 1'), ('Galaxy Cinemas', 'Screen 2'), ('CineVista', 'Screen 1'), ('Starlight Multiplex', 'Screen 1')]


def seed_database(db):
    for title, description, genre, language, minutes, released, poster in MOVIES:
        db.execute('INSERT OR IGNORE INTO movies(title,description,genre,language,duration_minutes,release_date,poster_url,status) VALUES(?,?,?,?,?,?,?,?)',
                   (title, description, genre, language, minutes, date.fromisoformat(released), POSTER + poster, 'showing'))

    for name, city, address in THEATRES:
        db.execute('INSERT OR IGNORE INTO theatres(name,city,address) VALUES(?,?,?)', (name, city, address))
    theatre_ids = {row['name']: row['theatre_id'] for row in db.execute('SELECT theatre_id,name FROM theatres')}

    screen_ids = []
    for theatre_name, screen_name in SCREENS:
        theatre_id = theatre_ids[theatre_name]
        db.execute('INSERT OR IGNORE INTO screens(theatre_id,name) VALUES(?,?)', (theatre_id, screen_name))
        screen_id = db.execute('SELECT screen_id FROM screens WHERE theatre_id=? AND name=?', (theatre_id, screen_name)).fetchone()['screen_id']
        screen_ids.append(screen_id)
        for row_index, row in enumerate('ABCDEF'):
            for seat_number in range(1, 11):
                kind = 'premium' if row_index >= 4 else 'regular'
                db.execute('INSERT OR IGNORE INTO seats(screen_id,row_label,seat_number,seat_type) VALUES(?,?,?,?)', (screen_id, row, seat_number, kind))

    now = datetime.now().replace(second=0, microsecond=0)
    for index, movie in enumerate(MOVIES):
        movie_id = db.execute('SELECT movie_id FROM movies WHERE title=?', (movie[0],)).fetchone()['movie_id']
        if db.execute('SELECT 1 FROM shows WHERE movie_id=? LIMIT 1', (movie_id,)).fetchone():
            continue
        screen_id = screen_ids[index % len(screen_ids)]
        day_offset = (index // len(screen_ids)) + 1
        start_hour = 12 + (index // len(screen_ids)) * 2
        starts_at = now.replace(hour=start_hour, minute=0) + timedelta(days=day_offset)
        regular = 160 + (index % 4) * 20
        db.execute('INSERT INTO shows(movie_id,screen_id,starts_at,regular_price,premium_price) VALUES(?,?,?,?,?)',
                   (movie_id, screen_id, starts_at, regular, regular + 80))
