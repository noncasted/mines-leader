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
local function save(k) s:saveCopyAs(""..k..".png") end
local function spark(x,y,c)
 box(x-1,y,3,1,c) box(x,y-2,1,5,c) pt(x,y,46)
end
local function ray(x,y,dx,dy,n,c)
 for j=0,n-1 do pt(x+j*dx,y+j*dy,c) end
end
local function reset()
 im:drawImage(Image{fromFile="base.png"})
 box(17,7,2,1,23)
 pt(17,7,46)
end
local gold={['#']=19,w=18,y=24,o=22,b=21,r=28,a=29,v=5}
local function helm()
 stamp(12,1,{
 '......#######....',
 '....##wyyyyyo##..',
 '..##wyyyyyyyyoo#.',
 '.#wyyoooooooyyoo#',
 '#yyoo#######oyyoo',
 '#oo##.......#oyyo',
 '###.........#oyoo',
 '............#oyo#',
 '...........#oyo#.',
 '..........#oyo#..',
 '..........#o##...',
 '..........##.....'
 },gold)
end
reset()
helm()
spark(19,2,24)
save("A")
reset()
stamp(15,4,{
 '..#####....',
 '.#wyyyo#...',
 '#wy###yo###',
 '#y#...#oyyo',
 '#o#...#o###',
 '.#y###o#...',
 '..#yyo#....',
 '...###.....'
},gold)
ray(9,7,1,0,7,24)
spark(8,7,18)
save("B")
reset()
stamp(14,0,{
 '...#.....#....',
 '...y#..#oy..y.',
 '...yo###yy#oy.',
 '..#oyyyyyyyo#.',
 '##wyyyoayyyoo#',
 'oyoo###r####oo',
 '##.....#....##'
},gold)
stamp(19,15,{'............#','.........##oy','.....####oyyo','..###oyyyyyoo','##wyyyyooo###','yyoooo###....'},gold)
save("C")
reset()
helm()
stamp(20,0,{
 '...###......',
 '..#aaarrr#..',
 '.#ar######..',
 '.#r#........',
 '.###........'
},gold)
stamp(23,8,{'..##....','.#yy####','#oyyyyyy','#oo##ooo','##...###'},gold)
spark(9,6,24)
save("D")
