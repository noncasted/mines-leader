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
for _,v in ipairs({{'A','HurtA'},{'B','HurtB'},{'C','HurtC'},{'D','HurtD'}}) do
 local src=Image{fromFile='./'..v[2]..'.png'}
 local bg=src:getPixel(0,0)
 for y=0,20 do for x=0,31 do
  local px=src:getPixel(x,y)
  if px==bg then
   local r=(x-15)^2+(y-11)^2
   pt(x,y,r<90 and 27 or (r<160 and 26 or 25))
  else im:drawPixel(x,y,px) end
 end end
 save(v[1])
end
