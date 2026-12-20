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
local function deck()
 box(3,10,24,10,37)
 box(4,11,22,8,17)
 box(4,12,22,1,13)
 box(4,14,22,1,13)
 box(4,16,22,1,13)
 box(4,18,22,1,13)
end
local function bad()
 card(10,1,0,40,38)
 box(11,3,7,8,38)
end
local function skull(x,y)
 stamp(x,y,{'.www.','wwwww','wgwgw','wwwww','.w.w.'},{w=18,g=37})
end
cave(19,27,28)
deck()
bad()
stamp(11,2,{'...r...','..ry...','.ry....','ryrrr..','...yr..','..yr...','.yr....','.r.....','r......'},{r=29,y=24})
ray(7,6,-1,-1,3,23)
ray(21,6,1,-1,3,23)
save("A")
cave(25,26,27)
card(5,3,1,27,19)
card(19,3,-1,27,19)
card(11,5,0,28,27)
stamp(10,8,{'...#####...','..#######..','.##a###a##.','.###a#a###.','.####a####.','.###a#a###.','.##a###a##.','..#######..','...#####...'},{['#']=37,a=29})
save('B')
cave(38,1,32)
card(4,5,1,28,19)
card(17,5,-1,28,19)
bad()
skull(12,4)
spark(7,4,29)
ray(13,15,1,1,3,23)
ray(17,15,-1,1,3,23)
save('C')
cave(38,7,8)
deck()
box(4,9,22,4,13)
box(5,10,20,2,28)
stamp(9,2,{'....ggg....','..ggwwggg..','.ggwwggggg.','.ggggggggg.','.gg##g##gg.','.gg##g##gg.','..ggggggg..','...gg#gg...','...gg#gg...'},{g=11,w=12,['#']=7})
box(7,11,2,5,10) box(20,12,2,3,10)
save('D')
