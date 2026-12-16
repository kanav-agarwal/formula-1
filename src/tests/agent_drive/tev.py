# evaluate an expression in the game on one circuit: python tev.py id "expr"
import sys;from h import *
async def main(b):
    for t in sys.argv[1].split(','):
        pg=await load(b,t,'practice',{'traffic':'off'});print(t,await pg.evaluate("s=>__t.ev(s)",sys.argv[2]));await pg.close()
run(main)
