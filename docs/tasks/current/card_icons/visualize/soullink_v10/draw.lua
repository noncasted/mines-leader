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
local function diag(y)
 for j=0,23 do
  local h=y-math.floor(j/2)
  pt(3+j,h+1,19)
  pt(3+j,h,24)
 end
 stamp(1,y-2,{'..rrr.','..rar.','.rar..','rarrr.','rr....'},{r=28,a=24})
 stamp(22,y-13,{'...www','owwssw','.swss.','..sw..','..s...'},{w=46,s=43,o=24})
end
local function mid()
 heart(3,9,false)
 heart(15,6,false)
 diag(19)
end
cave(37,25,26)
mid()
spark(14,14,24)
save("A")
cave(37,1,31)
heart(3,5,false)
heart(17,5,false)
ray(2,11,1,0,26,19)
ray(2,10,1,0,26,24)
stamp(0,8,{'ryy...','.ryy..','..yyy.','.ryy..','ryy...'},{r=29,y=24})
stamp(25,8,{'w.....','www...','wwwww.','sgg...','g.....'},{w=46,s=44,g=43})
spark(15,10,24)
save("B")
cave(37,25,26)
for j=0,2 do
 local x=9+j*5
 ray(x,12,0,-1,8,28)
 ray(x+1,11,0,-1,6,29)
 ray(x+2,10,0,-1,8,28)
end
mid()
ray(7,11,-1,-1,4,24)
ray(20,12,1,1,4,29)
spark(11,16,24)
save("C")
cave(37,25,26)
heart(3,7,false)
heart(15,6,false)
stamp(1,9,{'...................ggwwww','.................ggwwwss.','..............ggwwwwwss..','...........ggwwwwwsss....','........ggwwwwwsss.......','.....ggwwwwwsss..........','..yggwwwwsss.............','..yyyssss................','oooyyy...................','o...yy...................'},{w=46,g=5,s=4,y=24,o=22})
spark(20,9,46)
save("D")
