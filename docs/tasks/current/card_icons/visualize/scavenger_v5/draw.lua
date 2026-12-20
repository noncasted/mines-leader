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
local function card(x,y,lean,col,shade)
 for j=0,11 do
  local a=x+lean*math.floor(j/3)
  box(a-1,y+j,11,1,37)
  if j>0 and j<11 then box(a,y+j,9,1,18) end
  if j>1 and j<10 then
   box(a+1,y+j,7,1,shade)
   box(a+1,y+j,6,1,col)
   local m=math.max(0,2-math.abs(j-5))
   if j>=3 and j<=7 then box(a+4-m,y+j,1+2*m,1,18) end
  end
 end
end
local function chest()
 box(3,10,24,10,37)
 box(4,11,22,8,21)
 box(4,11,22,1,24)
 box(4,12,22,1,22)
 box(4,15,22,1,13)
 for _,x in ipairs({5,23}) do
  box(x,12,2,7,22)
  pt(x,13,18) pt(x,17,18)
 end
 box(12,12,6,6,19) box(13,12,4,5,24)
 box(14,13,2,2,19) pt(14,15,19)
end
local function bag()
 stamp(4,10,{
 '...################...',
 '...#wyyyyyyyyyyyoo#...',
 '....#oooooooooooo#....',
 '...#wwyyyyyyyyyooo#...',
 '..#wyyyyoooooyyyyoo#..',
 '.#wyyyooyyyyyoyyyooo#.',
 '.#wyyooyyyyyyoyyyooo#.',
 '.#yyyooyyyyyyyyyoooo#.',
 '..#oyyyyyyyyyyyoooo#..',
 '...#oooooooooooooo#...',
 '....##############....'
 },{['#']=19,w=17,y=15,o=21})
end
cave(38,7,8)
card(5,2,1,9,7)
card(17,1,-1,9,7)
bag()
spark(4,7,11)
save('A')
cave(25,32,33)
card(4,1,1,28,27)
card(18,0,-1,4,3)
chest()
spark(16,3,24)
save('B')
cave(38,1,2)
card(5,5,1,3,2)
card(13,4,0,9,7)
card(20,5,-1,28,27)
spark(11,3,24)
spark(27,14,24)
box(9,17,15,1,3)
save('C')
cave(38,7,8)
card(6,4,1,8,7)
card(16,2,-1,9,7)
spark(5,4,11)
spark(24,11,11)
ray(9,17,-1,1,3,11)
ray(14,17,0,1,4,10)
ray(20,16,1,1,4,11)
save('D')
