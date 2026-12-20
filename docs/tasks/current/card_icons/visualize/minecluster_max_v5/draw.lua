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
local function mine(x,y)
 stamp(x-2,y-2,{'.###.','#swg#','#wgr#','#ggg#','.###.'},{['#']=37,s=44,w=42,g=40,r=29})
end
local function main(x,y)
 stamp(x-4,y-4,{'....#....','..#####..','.#wsaaa#.','.#srrrg#.','##arwrg##','.#grrrg#.','.#ggggg#.','..#####..','....#....'},{['#']=37,w=24,s=44,a=42,g=40,r=28})
end
local function cross()
 for _,i in ipairs({-1,1}) do
  mine(14+i*7,10)
  mine(14,10+i*7)
 end
 main(14,10)
end
local function board(col)
 box(0,0,32,21,38)
 for y=-2,20,5 do for x=-3,31,5 do
  box(x,y,4,4,3) box(x+1,y+1,3,3,2)
 end end
 box(12,0,5,21,col)
 box(2,8,25,5,col)
end
local function tiny(x,y)
 box(x-1,y-1,3,3,37)
 pt(x,y,29)
 pt(x-1,y-1,45)
end
local function extra()
 for j=-2,2 do
  tiny(14+j*5,10) tiny(14,10+j*4)
 end
end
board(28)
extra()
main(14,10)
for j=-1,1,2 do
 for k=-1,1,2 do
  local x,y=14+j*5,10+k*5
  pt(x,y,24) pt(x-j,y,23) pt(x,y-k,23)
 end
end
save('A')
board(23)
extra()
main(14,10)
save('B')
board(28)
for j=-1,1,2 do
 mine(14+j*7,10)
 mine(14,10+j*7)
 for a=-2,2 do pt(14+j*(13-math.abs(a)),10+a,24) end
end
main(14,10)
ray(11,7,1,0,7,24)
ray(11,13,1,0,7,24)
save('C')
board(29)
extra()
main(14,10)
for x=10,18 do for y=6,14 do
 if im:getPixel(x,y)==p[40].rgbaPixel then pt(x,y,22) end
end end
spark(10,6,24)
spark(18,14,24)
save('D')
