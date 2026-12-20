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
box(0,0,32,21,38)
for y=0,20,7 do for x=-3,31,7 do box(x,y,6,6,3) box(x+1,y+1,5,5,2) end end
box(11,0,7,21,28)
box(4,7,21,7,28)
cross()
save("A")
box(0,0,32,21,13)
box(2,1,27,19,15)
box(4,2,23,17,17)
box(4,4,23,13,18)
box(1,3,2,15,16)
box(28,3,2,15,16)
box(13,2,3,17,29)
box(5,9,19,3,29)
for _,i in ipairs({-1,1}) do
 for _,j in ipairs({-1,1}) do
  local x,y=14+i*6,10+j*5
  ray(x-1,y-1,1,1,3,28)
  ray(x-1,y+1,1,-1,3,28)
 end
end
cross()
save("B")
box(0,0,32,21,25)
for x=0,31 do for y=0,20 do
 local d=(x-14)^2+(y-10)^2
 if d<97 then pt(x,y,26) end
 if d>66 and d<90 then pt(x,y,30) end
end end
box(13,0,3,21,28)
box(4,9,21,3,28)
for _,j in ipairs({-1,1}) do
 for a=-2,2 do
  pt(14+j*(10-math.abs(a)),10+a,24)
  pt(14+a,10+j*(10-math.abs(a)),24)
 end
end
main(14,10)
save("C")
box(0,0,32,21,1)
for x=-10,30,7 do
 for y=0,20 do
  if (y%7==0) then box(x, y,6,6,2) end
 end
end
for j=-1,1 do
 for k=-1,1 do
  if j*k==0 then
   local x,y=14+6*(j-k),10+3*(j+k)
   for a=-3,3 do
    local h=6-math.abs(a)*2
    box(x-h,y+a,2*h+1,1,30)
   end
  end
 end
end
mine(8,7) mine(20,7) mine(8,13) mine(20,13)
main(14,10)
save('D')
