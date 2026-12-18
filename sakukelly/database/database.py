"""Acceso a la base de datos SQLite de la biblioteca local, streaming,
descargas, historial, estadísticas y cola de scrobbles."""
import sqlite3, os, time, json
from pathlib import Path
try:
    from mutagen import File as MF
except Exception:
    MF = None
from sakukelly.config import HOME, EXT

class DB:
 def __init__(self, db_path=None):
  path = Path(db_path) if db_path else (HOME/"library.db")
  self.c=sqlite3.connect(path, timeout=15)
  try:
   self.c.execute("PRAGMA journal_mode=WAL")
  except Exception:
   pass
  self.c.execute("""CREATE TABLE IF NOT EXISTS songs(path TEXT PRIMARY KEY,title TEXT,artist TEXT,album TEXT,genre TEXT,year TEXT,duration REAL,fav INTEGER DEFAULT 0,rating INTEGER DEFAULT 0)""")
  self.c.execute("CREATE TABLE IF NOT EXISTS folders(path TEXT PRIMARY KEY)")
  self.c.execute("CREATE TABLE IF NOT EXISTS playlists(name TEXT PRIMARY KEY)")
  self.c.execute("CREATE TABLE IF NOT EXISTS pl(name TEXT,path TEXT,pos INTEGER,PRIMARY KEY(name,path))")
  self.c.execute("CREATE TABLE IF NOT EXISTS history(id INTEGER PRIMARY KEY AUTOINCREMENT,path TEXT,played_at INTEGER,completed INTEGER DEFAULT 0)")
  self.c.execute("CREATE TABLE IF NOT EXISTS playstats(path TEXT PRIMARY KEY,plays INTEGER DEFAULT 0,skips INTEGER DEFAULT 0,last_played INTEGER DEFAULT 0,seconds INTEGER DEFAULT 0)")
  self.c.execute("CREATE TABLE IF NOT EXISTS streams(id TEXT PRIMARY KEY,title TEXT,artist TEXT,thumb TEXT,duration REAL DEFAULT 0,fav INTEGER DEFAULT 0)")
  self.c.execute("CREATE TABLE IF NOT EXISTS stream_pl(name TEXT,id TEXT,pos INTEGER,PRIMARY KEY(name,id))")
  self.c.execute("CREATE TABLE IF NOT EXISTS local_video(path TEXT PRIMARY KEY,video_id TEXT,title TEXT,artist TEXT,thumb TEXT,offset_ms INTEGER DEFAULT 0,updated_at INTEGER DEFAULT 0)")
  self.c.execute("CREATE TABLE IF NOT EXISTS downloads(id TEXT PRIMARY KEY,title TEXT,artist TEXT,path TEXT,downloaded_at INTEGER DEFAULT 0)")
  self.c.execute("CREATE TABLE IF NOT EXISTS stream_history(id INTEGER PRIMARY KEY AUTOINCREMENT,stream_id TEXT,played_at INTEGER)")
  self.c.execute("CREATE TABLE IF NOT EXISTS artist_mbid(artist TEXT PRIMARY KEY,mbid TEXT,resolved_at INTEGER DEFAULT 0)")
  self.c.execute("""CREATE TABLE IF NOT EXISTS scrobble_queue(id INTEGER PRIMARY KEY AUTOINCREMENT,service TEXT,artist TEXT,title TEXT,album TEXT,duration_s INTEGER,listened_at INTEGER,attempts INTEGER DEFAULT 0)""")
  self.c.execute("""CREATE TABLE IF NOT EXISTS download_queue(
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    source_url TEXT NOT NULL,
    provider TEXT NOT NULL,
    title TEXT NOT NULL,
    artist TEXT,
    album TEXT,
    cover_url TEXT,
    target_folder TEXT NOT NULL,
    file_path TEXT,
    status TEXT NOT NULL DEFAULT 'queued',
    progress INTEGER DEFAULT 0,
    speed TEXT,
    eta TEXT,
    error_message TEXT,
    created_at INTEGER NOT NULL,
    completed_at INTEGER
  )""")
  self.c.execute("CREATE INDEX IF NOT EXISTS idx_download_status ON download_queue(status)")
  # Reset any downloads interrupted while in progress back to queued
  self.c.execute("UPDATE download_queue SET status='queued' WHERE status='downloading'")
  for stmt in ("ALTER TABLE songs ADD COLUMN mbid TEXT","ALTER TABLE songs ADD COLUMN loudness_lufs REAL"):
   try:self.c.execute(stmt)
   except Exception:pass  # la columna ya existe de una ejecución anterior

  self.c.commit()
 def tag(self,a,k,d=""):
  try:
   v=a.get(k)
   if not v:return str(d)
   item=v[0] if isinstance(v,(list,tuple)) else v
   if isinstance(item,bytes):
    item=item.decode("utf-8","replace")
   return str(item).replace("\x00","").strip() or str(d)
  except Exception:
   return str(d)
 def _safe_text(self,val,default=""):
  try:
   s=str(val if val is not None else default)
   return s.encode("utf-8","replace").decode("utf-8","replace").replace("\x00","")
  except Exception:
   return str(default)
 def scan(self,f):
  root=Path(f)
  if not root.exists() or not root.is_dir():
   return 0
  root_str=self._safe_text(root)
  self.c.execute("INSERT OR IGNORE INTO folders VALUES(?)",(root_str,))
  n=0
  seen_paths=set()
  def _on_err(_err):
   pass
  for dirpath,dirnames,filenames in os.walk(str(root),followlinks=False,onerror=_on_err):
   dirnames[:]=[d for d in dirnames if not d.startswith(".")]
   for fname in filenames:
    if fname.startswith("."):continue
    p=Path(dirpath)/fname
    if p.suffix.lower() not in EXT:continue
    try:
     if not p.is_file():continue
    except OSError:
     continue
    p_str=self._safe_text(p)
    seen_paths.add(p_str)
    t=self._safe_text(p.stem,"Sin título")
    ar,al,g,y,d="Artista desconocido","Álbum desconocido","","",0.0
    if MF:
     try:
      a=MF(str(p),easy=True)
      if a is not None:
       t=self.tag(a,"title",t)
       ar=self.tag(a,"artist",ar)
       al=self.tag(a,"album",al)
       g=self.tag(a,"genre","")
       y=self.tag(a,"date","")
       raw_d=getattr(getattr(a,"info",None),"length",0) or 0
       try:
        fd=float(raw_d)
        d=fd if (fd==fd and 0.0<=fd<86400.0) else 0.0
       except Exception:
        d=0.0
     except Exception:
      pass
    try:
     self.c.execute("""INSERT INTO songs(path,title,artist,album,genre,year,duration) VALUES(?,?,?,?,?,?,?)
     ON CONFLICT(path) DO UPDATE SET title=excluded.title,artist=excluded.artist,album=excluded.album,genre=excluded.genre,year=excluded.year,duration=excluded.duration""",
     (p_str,self._safe_text(t),self._safe_text(ar),self._safe_text(al),self._safe_text(g),self._safe_text(y),float(d)))
     n+=1
    except Exception:
     continue
  # Prune dead entries inside this folder that no longer exist on disk.
  try:
   prefix=root_str.rstrip(os.sep)+os.sep+"%"
   existing=[r[0] for r in self.c.execute("SELECT path FROM songs WHERE path LIKE ?",(prefix,)).fetchall()]
   dead=[ep for ep in existing if ep not in seen_paths and not Path(ep).exists()]
   for ep in dead:
    self.c.execute("DELETE FROM songs WHERE path=?",(ep,))
  except Exception:
   pass
  try:
   self.c.commit()
  except Exception:
   pass
  return n
 def remove_folder(self,f):
  f=str(Path(f))
  # Remove only the library registration. Files on disk are never deleted.
  self.c.execute("DELETE FROM folders WHERE path=?",(f,))
  prefix=f.rstrip(os.sep)+os.sep+"%"
  self.c.execute("DELETE FROM songs WHERE path LIKE ?",(prefix,))
  self.c.commit()

 def update_metadata(self,path,title=None,artist=None,album=None,year=None,genre=None,mbid=None):
  sets=[];vals=[]
  for col,val in (("title",title),("artist",artist),("album",album),("year",year),("genre",genre),("mbid",mbid)):
   if val is not None:sets.append(f"{col}=?");vals.append(val)
  if not sets:return
  vals.append(path)
  self.c.execute(f"UPDATE songs SET {','.join(sets)} WHERE path=?",vals);self.c.commit()

 def needs_metadata_cleanup(self,limit=None):
  sql="""SELECT path,title,artist,album,genre,year FROM songs
  WHERE artist='Artista desconocido' OR album='Álbum desconocido' OR year IS NULL OR year=''
  ORDER BY path"""
  if limit:sql+=f" LIMIT {int(limit)}"
  return self.c.execute(sql).fetchall()

 def songs(self,q="",fav=False):
  sql="SELECT path,title,artist,album,genre,year,duration,fav,rating FROM songs";a=[];w=[]
  if q:w.append("(title LIKE ? OR artist LIKE ? OR album LIKE ? OR genre LIKE ? OR year LIKE ?)");x=f"%{q}%";a=[x]*5
  if fav:w.append("fav=1")
  if w:sql+=" WHERE "+" AND ".join(w)
  return self.c.execute(sql+" ORDER BY artist COLLATE NOCASE,album COLLATE NOCASE,title COLLATE NOCASE",a).fetchall()
 def groups(self,col):
  if col not in ("artist","album","genre","year"):
   raise ValueError("Columna no permitida")
  return self.c.execute(f"SELECT {col},COUNT(*) FROM songs WHERE {col}<>'' GROUP BY {col} ORDER BY {col} COLLATE NOCASE").fetchall()
 def fav(self,p):self.c.execute("UPDATE songs SET fav=1-fav WHERE path=?",(p,));self.c.commit()
 def is_fav(self,p):
  if not p:return False
  x=self.c.execute("SELECT fav FROM songs WHERE path=?",(p,)).fetchone()
  if x:return bool(x[0])
  x=self.c.execute("SELECT fav FROM streams WHERE id=?",(p,)).fetchone()
  if x:return bool(x[0])
  return False
 def rate(self,p,n):self.c.execute("UPDATE songs SET rating=? WHERE path=?",(n,p));self.c.commit()

 # ---- ReplayGain (loudness EBU R128 medida con ffmpeg) ----------------
 def get_loudness(self,p):
  x=self.c.execute("SELECT loudness_lufs FROM songs WHERE path=?",(p,)).fetchone()
  return x[0] if x and x[0] is not None else None
 def set_loudness(self,p,lufs):
  self.c.execute("UPDATE songs SET loudness_lufs=? WHERE path=?",(lufs,p));self.c.commit()
 def unanalyzed_paths(self,limit=None):
  sql="SELECT path FROM songs WHERE loudness_lufs IS NULL ORDER BY path"
  if limit:sql+=f" LIMIT {int(limit)}"
  return [x[0] for x in self.c.execute(sql)]
 def loudness_progress(self):
  total=self.c.execute("SELECT COUNT(*) FROM songs").fetchone()[0]
  done=self.c.execute("SELECT COUNT(*) FROM songs WHERE loudness_lufs IS NOT NULL").fetchone()[0]
  return done,total

 # ---- MBIDs (MusicBrainz IDs), para scrobbling/similares/limpieza -----
 def get_song_mbid(self,p):
  x=self.c.execute("SELECT mbid FROM songs WHERE path=?",(p,)).fetchone()
  return x[0] if x and x[0] else None
 def set_song_mbid(self,p,mbid):
  self.c.execute("UPDATE songs SET mbid=? WHERE path=?",(mbid,p));self.c.commit()
 def get_artist_mbid(self,artist):
  x=self.c.execute("SELECT mbid FROM artist_mbid WHERE artist=?",(artist,)).fetchone()
  return x[0] if x else None  # puede ser None almacenado a propósito (ya se buscó y no hubo match)
 def artist_mbid_known(self,artist):
  x=self.c.execute("SELECT 1 FROM artist_mbid WHERE artist=?",(artist,)).fetchone()
  return x is not None
 def set_artist_mbid(self,artist,mbid):
  self.c.execute("""INSERT INTO artist_mbid(artist,mbid,resolved_at) VALUES(?,?,?)
  ON CONFLICT(artist) DO UPDATE SET mbid=excluded.mbid,resolved_at=excluded.resolved_at""",(artist,mbid,int(time.time())));self.c.commit()

 # ---- Cola de scrobbles (persistente, para no perder oyentes si falla la red) ----
 def queue_scrobble(self,service,artist,title,album,duration_s,listened_at):
  self.c.execute("INSERT INTO scrobble_queue(service,artist,title,album,duration_s,listened_at) VALUES(?,?,?,?,?,?)",
   (service,artist,title,album,duration_s,listened_at));self.c.commit()
 def pending_scrobbles(self,service,limit=25):
  return self.c.execute("SELECT id,artist,title,album,duration_s,listened_at,attempts FROM scrobble_queue WHERE service=? AND attempts<8 ORDER BY listened_at LIMIT ?",(service,limit)).fetchall()
 def drop_scrobble(self,sid):
  self.c.execute("DELETE FROM scrobble_queue WHERE id=?",(sid,));self.c.commit()
 def bump_scrobble_attempts(self,sid):
  self.c.execute("UPDATE scrobble_queue SET attempts=attempts+1 WHERE id=?",(sid,));self.c.commit()

 def pls(self):return [x[0] for x in self.c.execute("SELECT name FROM playlists ORDER BY name")]
 def newpl(self,n):self.c.execute("INSERT OR IGNORE INTO playlists VALUES(?)",(n,));self.c.commit()
 def addpl(self,n,p):
  pos=self.c.execute("SELECT COUNT(*) FROM pl WHERE name=?",(n,)).fetchone()[0];self.c.execute("INSERT OR IGNORE INTO pl VALUES(?,?,?)",(n,p,pos));self.c.commit()
 def plsongs(self,n):return self.c.execute("""SELECT s.path,s.title,s.artist,s.album,s.genre,s.year,s.duration,s.fav,s.rating FROM pl JOIN songs s ON s.path=pl.path WHERE pl.name=? ORDER BY pl.pos""",(n,)).fetchall()


 def upsert_stream(self,r):
  self.c.execute("""INSERT INTO streams(id,title,artist,thumb,duration) VALUES(?,?,?,?,?)
  ON CONFLICT(id) DO UPDATE SET title=excluded.title,artist=excluded.artist,thumb=excluded.thumb,duration=excluded.duration""",
  (r.get("id",""),r.get("title",""),r.get("artist",""),r.get("thumb",""),r.get("duration",0)));self.c.commit()
 def stream(self,i):
  x=self.c.execute("SELECT id,title,artist,thumb,duration,fav FROM streams WHERE id=?",(i,)).fetchone()
  return {"id":x[0],"title":x[1],"artist":x[2],"thumb":x[3],"duration":x[4],"fav":x[5]} if x else None
 def stream_fav(self,i):
  self.c.execute("UPDATE streams SET fav=1-fav WHERE id=?",(i,));self.c.commit()
 def stream_favs(self):
  return self.c.execute("SELECT id,title,artist,thumb,duration,fav FROM streams WHERE fav=1 ORDER BY artist COLLATE NOCASE,title COLLATE NOCASE").fetchall()
 def add_stream_pl(self,n,i):
  pos=self.c.execute("SELECT COUNT(*) FROM stream_pl WHERE name=?",(n,)).fetchone()[0]
  self.c.execute("INSERT OR IGNORE INTO stream_pl VALUES(?,?,?)",(n,i,pos));self.c.commit()
 def stream_plsongs(self,n):
  return self.c.execute("""SELECT s.id,s.title,s.artist,s.thumb,s.duration,s.fav FROM stream_pl p JOIN streams s ON s.id=p.id WHERE p.name=? ORDER BY p.pos""",(n,)).fetchall()

 def local_video(self,path):
  x=self.c.execute("SELECT video_id,title,artist,thumb,offset_ms FROM local_video WHERE path=?",(path,)).fetchone()
  return {"id":x[0],"title":x[1],"artist":x[2],"thumb":x[3],"offset_ms":x[4]} if x else None
 def set_local_video(self,path,r,offset_ms=0):
  self.c.execute("""INSERT INTO local_video(path,video_id,title,artist,thumb,offset_ms,updated_at) VALUES(?,?,?,?,?,?,?)
  ON CONFLICT(path) DO UPDATE SET video_id=excluded.video_id,title=excluded.title,artist=excluded.artist,thumb=excluded.thumb,offset_ms=excluded.offset_ms,updated_at=excluded.updated_at""",
  (path,r.get("id",""),r.get("title",""),r.get("artist",""),r.get("thumb",""),int(offset_ms),int(time.time())));self.c.commit()
 def clear_local_video(self,path):
  self.c.execute("DELETE FROM local_video WHERE path=?",(path,));self.c.commit()
 def set_local_video_offset(self,path,offset_ms):
  self.c.execute("UPDATE local_video SET offset_ms=? WHERE path=?",(int(offset_ms),path));self.c.commit()

 def recent(self,limit=80):
  return self.c.execute("""SELECT s.path,s.title,s.artist,s.album,s.genre,s.year,s.duration,s.fav,s.rating
  FROM history h JOIN songs s ON s.path=h.path GROUP BY s.path ORDER BY MAX(h.played_at) DESC LIMIT ?""",(limit,)).fetchall()
 def add_stream_history(self,i):
  self.c.execute("INSERT INTO stream_history(stream_id,played_at) VALUES(?,?)",(i,int(time.time())));self.c.commit()
 def recent_streams(self,limit=40):
  return self.c.execute("""SELECT s.id,s.title,s.artist,s.thumb,s.duration,s.fav FROM stream_history h
  JOIN streams s ON s.id=h.stream_id GROUP BY s.id ORDER BY MAX(h.played_at) DESC LIMIT ?""",(limit,)).fetchall()
 def add_download(self,i,title,artist,path):
  self.c.execute("""INSERT INTO downloads(id,title,artist,path,downloaded_at) VALUES(?,?,?,?,?)
  ON CONFLICT(id) DO UPDATE SET title=excluded.title,artist=excluded.artist,path=excluded.path,downloaded_at=excluded.downloaded_at""",
  (i,title,artist,path,int(time.time())));self.c.commit()
 def downloads(self):
  rows=self.c.execute("SELECT id,title,artist,path,downloaded_at FROM downloads ORDER BY downloaded_at DESC").fetchall()
  return [r for r in rows if Path(r[3]).exists()]
 def remove_download_record(self,i):
  self.c.execute("DELETE FROM downloads WHERE id=?",(i,));self.c.commit()

 def played(self,p):
  now=int(time.time());self.c.execute("INSERT INTO history(path,played_at) VALUES(?,?)",(p,now))
  self.c.execute("""INSERT INTO playstats(path,plays,last_played) VALUES(?,1,?)
  ON CONFLICT(path) DO UPDATE SET plays=plays+1,last_played=excluded.last_played""",(p,now));self.c.commit()
 def skip(self,p):
  self.c.execute("""INSERT INTO playstats(path,skips) VALUES(?,1)
  ON CONFLICT(path) DO UPDATE SET skips=skips+1""",(p,));self.c.commit()
 def smart(self,kind):
  rows=self.songs();st={x[0]:x[1:] for x in self.c.execute("SELECT path,plays,skips,last_played FROM playstats")}
  if kind=="Más escuchadas":return sorted(rows,key=lambda r:st.get(r[0],(0,0,0))[0],reverse=True)[:100]
  if kind=="No escuchadas recientemente":return sorted(rows,key=lambda r:st.get(r[0],(0,0,0))[2])[:100]
  if kind=="Favoritas":return [r for r in rows if r[7]]
  if kind=="Mejor valoradas":return sorted(rows,key=lambda r:r[8],reverse=True)[:100]
  return rows
 def stats(self):
  return self.c.execute("SELECT COALESCE(SUM(plays),0),COALESCE(SUM(seconds),0) FROM playstats").fetchone(),self.c.execute("SELECT path,plays FROM playstats ORDER BY plays DESC LIMIT 10").fetchall()

 # ---- Cola Persistente de Descargas (download_queue estilo Risuko) -------
 def queue_add_download(self, source_url, provider, title, artist="", album="", cover_url="", target_folder=""):
  now = int(time.time())
  cur = self.c.execute("""INSERT INTO download_queue(source_url, provider, title, artist, album, cover_url, target_folder, status, progress, created_at)
  VALUES(?,?,?,?,?,?,?,'queued',0,?)""", (str(source_url), str(provider), str(title), str(artist or ""), str(album or ""), str(cover_url or ""), str(target_folder or ""), now))
  self.c.commit()
  return cur.lastrowid

 def queue_list_downloads(self, status=None):
  if status:
   sql = "SELECT id, source_url, provider, title, artist, album, cover_url, target_folder, file_path, status, progress, speed, eta, error_message, created_at, completed_at FROM download_queue WHERE status=? ORDER BY id ASC"
   rows = self.c.execute(sql, (status,)).fetchall()
  else:
   sql = "SELECT id, source_url, provider, title, artist, album, cover_url, target_folder, file_path, status, progress, speed, eta, error_message, created_at, completed_at FROM download_queue ORDER BY id DESC"
   rows = self.c.execute(sql).fetchall()
  keys = ["id", "source_url", "provider", "title", "artist", "album", "cover_url", "target_folder", "file_path", "status", "progress", "speed", "eta", "error_message", "created_at", "completed_at"]
  return [dict(zip(keys, r)) for r in rows]

 def queue_get_download(self, item_id):
  row = self.c.execute("SELECT id, source_url, provider, title, artist, album, cover_url, target_folder, file_path, status, progress, speed, eta, error_message, created_at, completed_at FROM download_queue WHERE id=?", (int(item_id),)).fetchone()
  if not row:
   return None
  keys = ["id", "source_url", "provider", "title", "artist", "album", "cover_url", "target_folder", "file_path", "status", "progress", "speed", "eta", "error_message", "created_at", "completed_at"]
  return dict(zip(keys, row))

 def queue_update_status(self, item_id, status, progress=None, speed=None, eta=None, error_message=None, file_path=None):
  sets = ["status=?"]
  vals = [str(status)]
  if progress is not None:
   sets.append("progress=?")
   vals.append(int(progress))
  if speed is not None:
   sets.append("speed=?")
   vals.append(str(speed))
  if eta is not None:
   sets.append("eta=?")
   vals.append(str(eta))
  if error_message is not None:
   sets.append("error_message=?")
   vals.append(str(error_message))
  if file_path is not None:
   sets.append("file_path=?")
   vals.append(str(file_path))
  if status == "completed":
   sets.append("completed_at=?")
   vals.append(int(time.time()))
  vals.append(int(item_id))
  self.c.execute(f"UPDATE download_queue SET {','.join(sets)} WHERE id=?", vals)
  self.c.commit()

 def queue_delete_download(self, item_id):
  self.c.execute("DELETE FROM download_queue WHERE id=?", (int(item_id),))
  self.c.commit()

 def queue_clear_completed(self):
  self.c.execute("DELETE FROM download_queue WHERE status='completed'")
  self.c.commit()


def folder_rows(db, folder):
    root=Path(folder)
    return [r for r in db.songs() if Path(r[0]).parent == root]


def child_folders(db, folder):
    root=Path(folder); found=set()
    for r in db.songs():
        p=Path(r[0])
        try:
            rel=p.relative_to(root)
            if len(rel.parts)>1: found.add(str(root/rel.parts[0]))
        except ValueError:
            pass
    return sorted(found,key=str.casefold)
