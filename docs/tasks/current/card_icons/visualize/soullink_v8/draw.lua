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
local function sky()
 box(0,0,32,21,37)
 for j=0,20 do for i=0,31 do
  local q=(i-14)^2+(j-11)^2
  if q<190 then pt(i,j,25) end
  if q<122 then pt(i,j,26) end
  if q<94 then pt(i,j,27) end
  if q<70 then pt(i,j,28) end
 end end
 for i=1,29,4 do
  local f=math.floor((i-13)^2/14)
  ray(i,18,0,-1,math.max(1,11-f),25)
  ray(i+1,19,0,-1,math.max(2,7-f),37)
 end
end
local pal={['#']=37,w=45,s=43,g=41,b=40,r=28,o=29,y=24,p=35,v=33}
local skull={
 '....wwww....',
 '..wwwwwwss..',
 '.wwwwwwsssg.',
 'wwwwwwsssggg',
 'wwwswsssgggg',
 'w##swsssg##g',
 's#rrssggrr#g',
 's#oyrgg ryo#s',
 'gs##s##s##sg',
 '.wwsg##gssg.',
 '..gwwwwssg..',
 '..#s#s#s#g..',
 '...s.s.g....'}
skull[8]='s#oyrggryo#s'
local function link(y)
 for j=0,4 do
 stamp(3+j*5,y,{'.sssss.','sg###gs','g#####g','.ggggg.'},pal)
 end
end
sky()
link(11)
stamp(8,4,skull,pal)
for j=-1,1,2 do
 for k=0,5 do
  box(14+j*(6+k)-1,7-k,3,math.max(1,5-k),37)
  pt(14+j*(6+k),7-k,29)
 end
 ray(14+j*11,2,0,-1,2,29)
end
ray(12,1,0,1,3,29)
save('A')
sky()
local warrior={
 '....#.......',
 '...#g#......',
 '..#gsbb#....',
 '.#gsbbbb##..',
 '#gsbbbbbbb#.',
 '#sgggggggg#.',
 '#s#######r#.',
 '#gbrrooy###.',
 '#gbbbb#b#b#.',
 '#gbbgb#b#b#.',
 '.#gbgb#b##..',
 '..###b##....',
 '.#ggbbbbb#..',
 '#gsbbbbbbgg#'}
stamp(1,4,warrior,pal)
local opp={}
for j,v in ipairs(warrior) do opp[j]=v:reverse() end
stamp(18,4,opp,pal)
for j=0,2 do
 ray(14+j,3,0,1,13,28)
end
ray(12,11,1,0,6,30)
spark(15,11,24)
save('B')
sky()
for j=1,10 do
 box(14-j,1+j,2*j+1,18-j,38)
 box(14-j,1+j,1,3,33)
 box(14+j,1+j,1,3,33)
 if j>3 then box(17-j,1+j,2*j-5,16-j,37) end
end
stamp(8,6,{'r..........r','oro......oro','.ryyr..ryyr.','..rr....rr..'},pal)
link(14)
stamp(10,12,{'..oooo...','.orrrro..','or##r##o.','or##r##o.','.orr#ro..','..o#o#...'},pal)
save('C')
sky()
stamp(1,4,skull,pal)
stamp(17,4,skull,pal)
ray(17,2,-1,1,5,29)
ray(13,6,0,1,4,24)
ray(13,10,1,0,4,24)
ray(16,11,-1,1,4,29)
spark(14,10,18)
save('D')
