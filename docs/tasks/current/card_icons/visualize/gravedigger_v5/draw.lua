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
local function grave(x,y)
 stamp(x,y,{
 '....#####....',
 '..##wwwww##..',
 '.#wwsssssag#.',
 '#wssssssssag#',
 '#wsssgggssag#',
 '#wssssgsssag#',
 '#wssgggggsag#',
 '#wssssgsssag#',
 '#wssssgsssag#',
 '#wsassssssag#',
 '#wsassssssag#',
 '#wwwwwwwwwwa#',
 '#aaaaaaaaaaa#',
 '#############'
 },{['#']=38,w=44,s=43,a=42,g=40})
end
local function earth()
 for x=0,31 do
  local h=math.floor((x-15)^2/36)
  box(x,15+h,1,6,14)
  box(x,16+h,1,6,13)
  box(x,19+h,1,6,19)
 end
 box(7,16,2,1,15) box(12,18,3,1,14) box(23,17,2,1,15)
end
local function card(x,y)
 stamp(x,y,{
 '...######.',
 '.##wwwwwg#',
 '#wwggggwg#',
 '#wggbggwbg',
 '#wgbbbgwb#',
 '.wggbgggw#',
 '.wggbgggw#',
 '.gwgggggw#',
 '.gwgggwww#',
 '..wwww###.',
 '..###.....'
 },{['#']=7,w=12,g=10,b=7})
end
local function shovel()
 for j=0,6 do
  box(17+j,13-j,3,3,38)
  pt(18+j,14-j,22)
 end
 stamp(12,11,{'...###...','..#wss#..','.#wsass#.','#wsassss#','#wsasss#.','#wsssg#..','#wwwg#...','#####....'},{['#']=38,w=45,s=43,a=42,g=41})
end
cave(38,1,2)
grave(3,3)
earth()
shovel()
card(15,2)
spark(15,3,11)
save("A")
cave(38,7,8)
grave(6,4)
earth()
stamp(11,10,{
 '....g..g..g..g.',
 '....wg.wg.wg.wg',
 '.gg.wg.wg.wg.wg',
 '.wwgwggggggggg.',
 '..wwwwwwwwggg..',
 '...wwwwwwwgg...',
 '....wwwwggg....',
 '.....wwggg.....',
 '.....wwggg.....',
 '.....wwggg.....'
},{w=6,g=4})
card(13,1)
spark(12,5,11)
save("B")
cave(38,1,2)
grave(2,5)
earth()
stamp(13,2,{
 '......w........',
 '.....www.......',
 '....wwwww......',
 '...wwwwwww.....',
 '..wwwwwwwww....',
 '.....www.......',
 '.....www.......',
 '.....www.......',
 '.....www.......',
 '.....www.......',
 '.....www.......',
 '.....ww........'
},{w=11})
card(14,8)
spark(26,12,11)
save("C")
cave(38,1,7)
earth()
shovel()
card(7,4)
stamp(16,6,{
 '.....####....',
 '...##wwww##..',
 '..#wwwwwwww#.',
 '..#wwwwwwww#.',
 '.#wwggwggww#.',
 '.#wwggwggww#.',
 '.#wwwwgwwws#.',
 '..#swwwwws#..',
 '...##wsws#...',
 '.....####....'
},{['#']=38,w=18,s=17,g=38})
spark(6,6,11)
spark(17,4,11)
save("D")
