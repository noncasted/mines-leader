local p={}
for h in io.lines("../apollo.txt") do
 table.insert(p,Color{r=tonumber(h:sub(2,3),16),g=tonumber(h:sub(4,5),16),b=tonumber(h:sub(6,7),16)})
end
local s=Sprite(32,21)
local im=s.cels[1].image
local function pt(x,y,c)
 if x>=0 and x<32 and y>=0 and y<21 then im:drawPixel(x,y,p[c]) end
end
local function box(x,y,w,h,c)
 for a=x,x+w-1 do for b=y,y+h-1 do pt(a,b,c) end end
end
local function stamp(x,y,rows,pal)
 for j,row in ipairs(rows) do
  for i=1,#row do
   local c=pal[row:sub(i,i)]
   if c then pt(x+i-1,y+j-1,c) end
  end
 end
end
local function save(k) s:saveCopyAs(""..k..".png") end
local function tile(x,y,a,b,c)
 box(x,y,6,6,a) box(x+1,y+1,5,5,c) box(x+1,y+1,4,4,b)
end
local function grid()
 box(0,0,32,21,38)
 for y=-3,20,7 do for x=-2,31,7 do tile(x,y,3,2,1) end end
end
local paw={
 '.....##..##.....',
 '....#ww##ww#....',
 '....#wy##wy#....',
 '.##.#yy##yy#.##.',
 '#ww##yo##yo##ww#',
 '#wy#.##..##.#wy#',
 '#yy#..####..#yy#',
 '#yo#.#wwyy#.#yo#',
 '.##.#wyyyyy#.##.',
 '...#wyyyyyyo#...',
 '..#wyyyyyyyyo#..',
 '..#yyyyyyyyoo#..',
 '..#oyyyoooyoo#..',
 '...#ooo###oo#...',
 '....###...##....'}
local gold={['#']=37,w=18,y=24,o=22}
local function sparkle(x,y,c)
 box(x-1,y,3,1,c) box(x,y-2,1,5,c) pt(x,y,46)
end
grid()
for i=-1,1 do for j=-1,1 do
 if math.abs(i)+math.abs(j)<=1 then tile(12+7*i,4+7*j,6,5,4) end
end end
stamp(7,3,paw,gold)
sparkle(25,13,6)
save("A")
local function disc(x,y,r,c)
 for a=-r,r do for b=-r,r do if a*a+b*b<=r*r+r/2 then pt(x+a,y+b,c) end end end
end
local function small(x,y,c)
 stamp(x,y,{ '..x.x..','..x.x..','x.....x','x..x..x','..xxx..','.xxxxx.','.xx.xx.' },{x=c})
end
box(0,0,32,21,1)
for y=0,20 do
 for x=0,31 do
  if x+y>30 then pt(x,y,2) end
  if x+y>40 then pt(x,y,3) end
 end
end
for j=0,7 do disc(17+j,11+j,2,37) end
for j=0,6 do disc(17+j,11+j,1,22) pt(18+j,10+j,24) end
disc(12,9,9,37) disc(12,9,8,22) disc(12,8,7,24)
disc(12,9,7,1) disc(12,9,6,5) disc(12,10,5,6)
small(9,6,1)
box(8,5,2,1,46) box(7,6,1,2,46)
sparkle(21,5,5)
save("B")
box(0,0,32,21,7)
for y=0,20 do for x=0,31 do
 if x-y>6 then pt(x,y,8) end
 if x-y>16 then pt(x,y,9) end
end end
stamp(3,1,{
 '.......########.......',
 '.....##wwyyyyyy##.....',
 '...##yyooooyyyyyy##...',
 '..#ooyyooyyywwyyyoo#..',
 '.#oobboyyyoowwyyyoob#.',
 '#oobbboyyoobwwyyyoobb#',
 '#obbbboyybbbwyyyyoobb#',
 '#obbbboyyb#bwwy#yoobb#',
 '#obbbboyyb#bwwy#yoobb#',
 '#obbbboyybbwwwwyyoobb#',
 '#bbbbb#oywwwwwwww#bbb#',
 '.#bbbb#owww#####w#bbb#',
 '..#bbb#owww#gg##w#bb#.',
 '...###.#owww###ww###..',
 '........#ooww#ww#.....',
 '.........#ooo#oo#.....',
 '..........######......'
},{['#']=37,w=18,y=23,o=21,b=20,g=42})
box(0,18,32,3,7)
for x=0,31,4 do box(x,17,1,2,9) pt(x-1,16,10) end
sparkle(26,12,11)
save("C")
grid()
small(3,12,24)
small(10,6,18)
small(17,1,24)
sparkle(24,13,11)
save("D")
