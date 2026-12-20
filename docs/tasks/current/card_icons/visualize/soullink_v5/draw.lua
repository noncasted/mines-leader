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
local function cave(a,b,c)
 box(0,0,32,21,a)
 for x=0,31 do
  local h=math.floor((x-14)^2/26)
  box(x,h+1,1,20,b)
  box(x,h+7,1,16,c)
 end
 for j=0,4 do
  box(0,j,5-j,1,38)
  box(26+j,j,6-j,1,38)
 end
end
local function heart(x,y,blue)
 stamp(x,y,{
 '.###...###.',
 '#waa#.#aaa#',
 '#wwra#arrb#',
 '#warrrrrrb#',
 '#arrrrrrbb#',
 '.#rrrrrbb#.',
 '..#rrrbb#..',
 '...#rbb#...',
 '....#b#....',
 '.....#.....'
 },blue and {['#']=37,w=46,a=6,r=4,b=3} or {['#']=37,w=18,a=29,r=28,b=27})
end
local function pair(b)
 cave(38,1,31)
 heart(1,5,false)
 heart(19,5,b)
end
pair(false)
for j=0,2 do
 stamp(8+j*4,9,{'.oooo.','owwwwo','ow..yo','.oyyo.'},{o=21,w=24,y=22})
end
spark(14,10,24)
save("A")
pair(true)
stamp(8,3,{
 '.......ww......',
 '......ww.......',
 '.....ww........',
 '....ww.........',
 '...ww..........',
 '..wwwwwwwwww...',
 '.........ww....',
 '........ww.....',
 '.......ww......',
 '......ww.......',
 '.....ww........',
 '....ww.........'
},{w=24})
spark(14,8,18)
ray(4,7,1,1,5,19)
ray(22,7,1,1,5,1)
save('B')
cave(25,32,33)
for j=0,2 do
 local y=4+j*5
 ray(8,y,1,0,14,34)
end
stamp(7,4,{
 '..ss.......ss..',
 '.s..s.....s..s.',
 's....s...s....s',
 '......s.s......',
 '.......s.......',
 '......s.s......',
 's....s...s....s',
 '.s..s.....s..s.',
 '..ss.......ss..'
},{s=36})
heart(1,6,false)
heart(18,6,false)
spark(14,8,46)
spark(5,3,36)
spark(23,16,36)
save('C')
cave(25,26,27)
heart(4,8,false)
heart(14,5,false)
stamp(2,7,{
 '.........................ss',
 '.....................ssssw.',
 '.................sssswwws..',
 '.............sssswwws......',
 '.........sssswwws..........',
 '....ysssswwws..............',
 '....yywws..................',
 '..ooyyy....................',
 'oo...y.....................'
},{s=5,w=46,y=24,o=22})
spark(23,9,6)
save('D')
