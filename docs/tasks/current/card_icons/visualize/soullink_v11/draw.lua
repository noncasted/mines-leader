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
local function hole(x,y)
 pt(x,y-1,19)
 pt(x+1,y-1,29)
 pt(x,y+1,19)
 pt(x+1,y+1,29)
 pt(x,y,37)
end
local function pierce(height,speed,ice)
 local function Y(x) return height-math.floor(x/speed) end
 local c=ice and 6 or 24
 for x=1,29 do
  pt(x,Y(x),c)
  pt(x,Y(x)+1,ice and 4 or 21)
 end
 heart(3,Y(8)-4,false)
 heart(16,Y(21)-4,false)
 for _,x in ipairs({6,11,19,24}) do hole(x,Y(x)) end
 for x=2,26 do
  if x<6 or x>11 and x<19 or x>24 then
   pt(x,Y(x),c)
   pt(x,Y(x)+1,ice and 4 or 21)
  end
 end
 if speed>10 then
  stamp(0,Y(0)-2,{'ry....','.ry...','..ryy.','.ry...','ry....'},{r=29,y=c})
  stamp(26,Y(26)-2,{'w.....','www...','wwwww.','sgg...','g.....'},{w=46,s=44,g=43})
 else
  stamp(0,Y(0)-3,{'..rrr.','..rar.','.rar..','rarrr.','rr....'},{r=28,a=c})
  stamp(25,Y(25)-2,{'..www','owwss','.swss','..sw.'},{w=46,s=43,o=c})
 end
end
cave(37,25,26)
pierce(16,3,false)
save('A')
cave(37,1,31)
pierce(10,100,false)
spark(15,10,24)
save('B')
cave(37,25,26)
for j=0,3 do
 local x=7+j*5
 ray(x,12,0,-1,8,28)
 ray(x+1,11,0,-1,6,29)
 ray(x+2,10,0,-1,8,28)
end
pierce(14,5,false)
spark(14,12,24)
save('C')
cave(38,1,2)
pierce(15,4,true)
spark(14,12,6)
save('D')
