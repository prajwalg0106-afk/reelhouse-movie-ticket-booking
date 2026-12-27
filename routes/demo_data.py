from datetime import datetime, timedelta
NOW = datetime.now().replace(second=0, microsecond=0)
POSTER = 'https://image.tmdb.org/t/p/w500/'
MOVIES = [
 {'movie_id':1,'title':'Oppenheimer','description':'A brilliant physicist confronts the weight of building the first atomic weapon.','genre':'Drama','language':'English','duration_minutes':180,'release_date':datetime(2023,7,21).date(),'poster_url':POSTER+'ptpr0kGAckfQkJeJIt8st5dglvd.jpg','status':'showing'},
 {'movie_id':2,'title':'Dune: Part Two','description':'Paul Atreides unites with Chani and the Fremen as the fate of Arrakis unfolds.','genre':'Science Fiction','language':'English','duration_minutes':166,'release_date':datetime(2024,3,1).date(),'poster_url':POSTER+'1pdfLvkbY9ohJlCjQH2CZjjYVvJ.jpg','status':'showing'},
 {'movie_id':3,'title':'Spider-Man: Across the Spider-Verse','description':'Miles Morales swings into a multiverse of extraordinary Spider-people.','genre':'Animation','language':'English','duration_minutes':140,'release_date':datetime(2023,6,2).date(),'poster_url':POSTER+'8Vt6mWEReuy4Of61Lnj5Xj704m8.jpg','status':'showing'},
 {'movie_id':4,'title':'The Batman','description':'A young Batman investigates a trail of clues through Gotham City.','genre':'Crime','language':'English','duration_minutes':176,'release_date':datetime(2022,3,4).date(),'poster_url':POSTER+'74xTEgt7R36Fpooo50r9T25onhq.jpg','status':'showing'},
 {'movie_id':5,'title':'Interstellar','description':'Explorers travel beyond this galaxy in search of a home for humanity.','genre':'Science Fiction','language':'English','duration_minutes':169,'release_date':datetime(2014,11,7).date(),'poster_url':POSTER+'gEU2QniE6E77NI6lCU6MxlNBvIx.jpg','status':'showing'},
 {'movie_id':6,'title':'Inside Out 2','description':'Riley enters her teenage years with a whole new set of emotions.','genre':'Animation','language':'English','duration_minutes':96,'release_date':datetime(2024,6,14).date(),'poster_url':POSTER+'vpnVM9B6NMmQpWeZvzLvDESb2QY.jpg','status':'showing'},
 {'movie_id':7,'title':'Barbie','description':'Barbie and Ken discover the real world beyond Barbie Land.','genre':'Comedy','language':'English','duration_minutes':114,'release_date':datetime(2023,7,21).date(),'poster_url':POSTER+'iuFNMS8U5cb6xfzi51Dbkovj7vM.jpg','status':'showing'},
 {'movie_id':8,'title':'The Super Mario Bros. Movie','description':'Mario and friends embark on a colorful adventure across the Mushroom Kingdom.','genre':'Adventure','language':'English','duration_minutes':92,'release_date':datetime(2023,4,5).date(),'poster_url':POSTER+'qNBAXBIQlnOThrVvA6mA2B5ggV6.jpg','status':'showing'},
]
SHOWS=[]
for i,m in enumerate(MOVIES):
 SHOWS.append({'show_id':i+1,'movie_id':m['movie_id'],'screen_id':i%3+1,'starts_at':NOW+timedelta(days=1+i%4,hours=(i*2)%8),'regular_price':180.0+(i%3)*20,'premium_price':260.0+(i%3)*20,'screen_name':f'Screen {i%3+1}','theatre_name':'Galaxy Cinemas' if i%2==0 else 'CineVista','city':'Bengaluru' if i%2==0 else 'Mysuru','title':m['title']})
def movie(movie_id): return next((dict(m) for m in MOVIES if m['movie_id']==movie_id),None)
def show(show_id): return next((dict(s) for s in SHOWS if s['show_id']==show_id),None)
def seats_for(show_id,bookings=()):
 occupied={4,5,16,27}
 for booking in bookings:
  if booking.get('show_id')==show_id and booking.get('status')=='confirmed': occupied.update(booking.get('seat_ids',[]))
 rows=[]; seat_id=1
 for row in 'ABCDEF':
  for number in range(1,11):
   rows.append({'seat_id':seat_id,'row_label':row,'seat_number':number,'seat_type':'premium' if row in 'EF' else 'regular','booked':seat_id in occupied}); seat_id+=1
 return rows
