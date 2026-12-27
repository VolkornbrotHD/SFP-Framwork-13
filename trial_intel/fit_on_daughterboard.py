"""Trial 1: can a 25 x 25 mm Intel chip replace the FPGA under the SFP+ cage? Tries every position on the present daughterboard.
Only geometry, reads nothing but the numbers below (from layout/place_daughterboard.py and mechanical/build_enclosure.py).
The part outside the laptop may be 35 mm wide (Leia, 27 December 2026): W2 is the extra width on each side."""
BODY=25.05                       # 82599 data sheet, figure 11-18, maximum
LEGS=[(15+o,-3+d) for d,o in [(-37.1,-7.125),(-37.1,1.45),(-32.1,7.125),(-27.1,-7.125),(-22.1,7.125),(-17.1,-7.125),(-17.1,-1.45),(-17.1,3.95),(-14.3,-7.125),(-14.3,7.125),(-12.1,7.125),(-9.6,-7.125),(-9.6,7.125),(-7.1,-7.125),(-4.6,-7.125),(-4.6,7.125),(-2.1,7.125),(0,-4.8),(0,0),(0,4.8)]]
PEGS=[(10.2,-9.2),(19.8,-9.2)]   # holes for the SFP+ connector's pegs
GONE=[(22.125,-35.1),(7.875,-30.1),(22.125,-25.1)]   # the three legs Leia wants to leave out (2, 16 and 17 in HCTL's drawing)
def case(W2):
    a,b=1.1-W2,28.9+W2
    return {'front screw blocks':[(a,-45,a+5,-39.7),(b-5,-45,b,-39.7)],'rear screw blocks':[(a,-10.8,a+5,-5.6),(b-5,-10.8,b,-5.6)],'mainboard tongue with J2':[(9,-19.4,21,1.6)],'case ledges':[(a,-45,a+1.25,-5.6),(b-1.25,-45,b,-5.6)]},(a+.2,-44.6,b-.2,-1.3)
near=lambda a,b:abs(a[0]-b[0])<.01 and abs(a[1]-b[1])<.01
def test(x,y,BLOCKS,BOARD):
    x0,y0,x1,y1=x-BODY/2,y-BODY/2,x+BODY/2,y+BODY/2
    legs=[l for l in LEGS if x0-.5<l[0]<x1+.5 and y0-.5<l[1]<y1+.5]
    return dict(legs=len(legs),left=len([l for l in legs if not any(near(l,g) for g in GONE)]),pegs=sum(x0-.8<p[0]<x1+.8 and y0-.8<p[1]<y1+.8 for p in PEGS),
        hits=[n for n,b in BLOCKS.items() if any(x0<q[2] and q[0]<x1 and y0<q[3] and q[1]<y1 for q in b)],out=x0<BOARD[0] or x1>BOARD[2] or y0<BOARD[1] or y1>BOARD[3])
def main():
    for W2 in (0,2.5):
        blocks,board=case(W2);R=[];w=(board[2]-board[0]-BODY)/2
        for i in range(0,20):
            for j in range(-int(w*10),int(w*10)+1):
                y=board[1]+BODY/2+i;t=test(15+j/10,y,blocks,board)
                if not t['out']:R.append((t['left'],t['pegs'],len(t['hits']),round(15+j/10,1),round(y,2),t))
        print('\n%.0f mm wide outside: %d positions tried, free: %d, fewest legs still in the way without the three: %d'%(30+2*W2,len(R),sum(r[0]+r[1]+r[2]==0 for r in R),min(r[0] for r in R)))
        for y in sorted({r[4] for r in R}):
            r=min(q for q in R if q[4]==y);t=r[5]
            if y<-22:print('  chip y %.1f to %.1f, centre x %.1f: legs under the chip %d, without the three %d; also hits: %s'%(y-BODY/2,y+BODY/2,r[3],t['legs'],t['left'],', '.join(t['hits']) or 'nothing'))
if __name__=='__main__':main()
