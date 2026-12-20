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
local function pick(x,y,edge,band)
 for j=13,0,-1 do
  box(x+5+j,y+3+j,4,4,37)
 end
 for j=0,13 do
  box(x+6+j,y+4+j,2,2,21)
  pt(x+7+j,y+4+j,23)
  pt(x+6+j,y+5+j,14)
 end
 for j=0,2 do
  ray(x+13+j*2,y+14+j*2,1,-1,3,19)
 end
 stamp(x,y,{
 '.........#########.',
 '.......##wwwsssgg#.',
 '.....##wwssgg####..',
 '....#awssgg##......',
 '...#a#aa###........',
 '..#wsa#o#..........',
 '.#wsga##...........',
 '.#wsg#.............',
 '#wsg#..............',
 '#sg#...............',
 '#sg#...............',
 '#g#................',
 '#g#................',
 '##.................'
 },{['#']=37,w=46,s=edge,g=3,a=band,o=21})
end
local rock={
 '.....##.........................',
 '...##ss##........###............',
 '###hssssg#.....##sss#.......####',
 'gssshssggg#..##ssssgg##....#sggg',
 'ggggg#ggggg##sssggggggg####sgggg',
 'gggggg####gggggggggggggggggggggg',
 'gggggggggggggggggggggggggggggggg'}
local function stone()
 stamp(0,14,rock,{['#']=38,s=41,g=40,h=42})
end
local function burst(x,y)
 for i=0,2 do
  box(x-2+i,y-1-i,5-i*2,3+2*i,30)
 end
 ray(x-2,y-2,-1,-1,4,23)
 ray(x+1,y-1,1,-1,5,24)
 ray(x+2,y,1,0,5,23)
 box(x-1,y-1,3,3,24)
 spark(x,y,18)
 pt(x+7,y-5,24) pt(x-3,y-6,29)
end
local function crack()
 cave(25,26,27)
 stone()
 ray(8,14,1,1,4,29)
 ray(11,17,1,0,5,29)
 ray(16,17,1,1,4,29)
 ray(7,14,-1,1,6,29)
 ray(8,14,1,1,3,24)
 ray(8,16,-1,1,5,23)
 ray(11,12,1,-1,3,30)
 pt(14,9,24)
 ray(4,12,-1,-1,3,23)
end
local function gilt()
 pick(8,1,24,23)
 for x=8,25 do for y=1,14 do
  if im:getPixel(x,y)==p[3].rgbaPixel then pt(x,y,22) end
 end end
 ray(18,9,-1,1,4,24)
 ray(20,11,-1,1,4,22)
end
crack()
gilt()
spark(8,14,24)
spark(19,2,24)
stamp(16,4,{'..y..','.ywy.','ywgwY','.ywy.','..y..'},{y=22,Y=24,w=24,g=46})
ray(11,17,0,1,4,23)
save("A")
crack()
gilt()
stamp(16,1,{'.....ww....','...wwyyww..','..wyooooow.','.wyoo#ooyw.','wyo##ooooy.','yo##ooyyy..','o##ooy.....'},{w=18,y=23,o=21,['#']=37})
burst(8,14)
ray(13,17,1,0,5,24)
save("B")
crack()
gilt()
stamp(14,3,{'..##..','.#wa#.','#waaa#','#aabb#','.#bb#.','..##..'},{['#']=22,w=46,a=6,b=4})
spark(8,14,24)
ray(10,18,0,1,3,24)
ray(18,15,1,-1,4,30)
pt(22,10,24)
save("C")
crack()
for j=0,3 do
 ray(2+j,9-j,1,-1,6,29)
end
gilt()
burst(8,14)
spark(18,3,24)
ray(10,17,1,1,4,23)
ray(15,17,1,-1,3,24)
save("D")
