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
 box(15,9,1,5,37)
 pt(16,10,46)
end
local function halo()
 for x=-11,11 do for y=-11,11 do
  local q=x*x+y*y
  if q>=77 and q<96 then pt(15+x,11+y,23) end
 end end
end
reset()
halo()
spark(6,11,24)
spark(15,2,24)
spark(24,11,24)
save("A")
reset()
for j=0,2 do
 ray(10,11+j,-1,-1,6-j,29)
 ray(9,12+j,-1,-1,5-j,23)
end
ray(10,13,-1,0,6,29)
ray(9,14,-1,0,3,23)
ray(10,9,-1,-1,5,24)
spark(5,4,24)
save("B")
reset()
for j=-1,1,2 do
 ray(15+j*6,11,j,0,8,24)
 ray(15,11+j*5,0,j,5,24)
end
spark(4,11,30)
spark(26,11,30)
save("C")
reset()
for j=0,3 do
 ray(11-j,8+j,-1,-1,6,29)
end
ray(10,10,-1,-1,6,24)
ray(13,6,-1,-1,5,23)
ray(16,15,1,1,6,22)
ray(14,15,-1,1,6,22)
spark(15,17,24)
save("D")
