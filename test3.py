import psycopg
import time

db_config = {
  'host': 'localhost',
  'port': 5432,
  'dbname': 'k18db',
  'user': 'sks',
  'password': 'beamtime'
  }
iout = 0
vout = 0

while True:
  with psycopg.connect(**db_config) as conn:
    with conn.cursor() as cur:
      iout += 1
      vout += 1
      status= 'true'
      sql=f"""
      INSERT INTO test(iout,vout,status)
      VALUES(%s,%s,%s)
      """
      values= (iout,vout,status)
      cur.execute(sql,values)
      conn.commit()
      time.sleep(1)
