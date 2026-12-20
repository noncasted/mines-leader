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
local function ring(x,y,a,b,c)
 for j=-6,6 do for i=-6,6 do
  local q=i*i+j*j
  if q<=44 and q>=11 then pt(x+i,y+j,37) end
  if q<=37 and q>=16 then pt(x+i,y+j,j<0 and a or b) end
  if q<=36 and q>=26 and j<0 then pt(x+i,y+j,c) end
 end end
end
cave(25,31,32)
ring(10,9,23,22,18)
ring(19,11,5,4,46)
ray(14,12,1,-1,3,22)
ray(14,11,1,-1,3,24)
spark(6,5,24)
spark(23,15,6)
save("A")
local function spirit(x,y,flip,c,d,e)
 local t={
 '...www....',
 '..waaaaw..',
 '.waaaaabw.',
 '.waa#a#bw.',
 '.waa#a#bw.',
 '.waaaaaab.',
 '..waaaabb.',
 '..waaabb..',
 '...waab...',
 '....waaab.',
 '......wwab',
 '.........w'}
 for j,row in ipairs(t) do
  local pal={w=c,a=d,b=e,['#']=37}
  for i=1,#row do
   local v=pal[row:sub(i,i)]
   if v then pt(x+(flip and 10-i or i-1),y+j-1,v) end
  end
 end
end
cave(38,31,1)
spirit(3,3,false,6,5,4)
spirit(17,3,true,36,35,33)
ray(12,14,1,1,3,6)
ray(17,14,-1,1,3,36)
spark(15,9,46)
save("B")
cave(25,26,27)
stamp(1,5,{
 '.............................',
 '.............................',
 '.............................',
 '.............................',
 'wwwww..........aaaa.....wwwww',
 'aaawwawwwwwwwwooooaaooooaawwa',
 'aaaaaaawwwwooooaaaaoooooaaaaa',
 'aaaaaaaawwoooaaaaaaaooooaaaaa',
 'ooooooaaaaaaooaaaaaaooooooaaa',
 '.....ooawawawwooooaoo........',
 '.......oaoaoaaooo............',
 '.........oooooo..............'
},{w=18,a=16,o=14,r=28})
stamp(11,2,{'...r...','..rar..','.raaar.','.rwarr.','.rrrrr.','..rrr..'},{w=18,r=28,a=29})
box(4,9,2,6,21) box(23,9,2,6,21)
ray(4,9,0,1,6,23) ray(24,9,0,1,6,23)
save("C")
cave(38,1,31)
ring(7,12,42,41,44)
ring(22,12,42,41,44)
for j=0,3 do
 stamp(6+j*4,4,{'..aaa..','.wggga.','.a...a.','.aaaaa.'},{w=46,g=42,a=43})
end
stamp(10,4,{'....mmm....','..mmwwwmm..','.mwwwwwwmm.','.mwggwggmm.','.mwggwggmm.','..mwwgwwm..','...mwwwm...','...mwmwm...','....mmm....'},{w=36,m=33,g=25})
spark(15,3,36)
save("D")
