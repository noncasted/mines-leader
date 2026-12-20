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
cave(25,26,27)
stamp(4,1,{
 '......#####......',
 '.....#wwwwao.....',
 '....#waaaaao#....',
 '....#a#a#a#o#....',
 '....#aa#aaao#....',
 '....#a#a#a#o#....',
 '.....#aaaao#.....',
 '.####oaaaaao####.',
 '#waaaaaaaaaaaaao#',
 '#aaooaaaaaaoooob#',
 '.####oaaaaoo####.',
 '....#aaaraaao....',
 '....#aarrrabo....',
 '....#aaaraabo....',
 '...#aaoo#oaao....',
 '..#waao..#aaao...',
 '..#aao...#aabo...',
 '...##.....###....'
},{['#']=19,w=18,a=16,o=15,b=14,r=28})
ray(13,13,1,-1,10,46)
box(21,3,3,3,28) pt(21,3,24)
spark(13,13,29)
save('A')
local function shield(x,c,d)
 stamp(x,5,{
 '.wwwwwwwww.',
 'wyrrrrrrryw',
 'wyrrrgrrryw',
 'wyrrgrrrryw',
 'wyrrgggrryw',
 'wyrddgrddyw',
 '.yddgddddy.',
 '..yydgddy..',
 '....yywy...',
 '.....y.....'
},{w=18,y=23,r=c,d=d,g=38})
end
cave(38,1,2)
shield(1,28,27) shield(18,4,3)
ray(11,9,1,0,9,24)
spark(15,9,18)
save('B')
local function mask(x,y,c,g)
 stamp(x,y,{
 'w.......w.',
 'ww.....ww.',
 '.wwwwwww..',
 '.wgggggw..',
 '#wwgggww#.',
 '#gg#g#gg#.',
 '.#ggggg#..',
 '..#g#g#...',
 '...###....'
},{w=c,g=g,['#']=37})
end
cave(25,31,32)
mask(2,3,36,33)
mask(18,9,6,4)
ray(11,6,1,1,8,36)
ray(11,9,1,1,8,5)
spark(15,11,46)
save('C')
cave(38,1,2)
stamp(10,1,{
 '.....yyy.....',
 '...yywwwyy...',
 '..ywaaaaawy..',
 '.ywaabbbaawy.',
 '.ywabbbbbaoy.',
 'ywabbbbbbbboy',
 'ywabbbbbbbboy',
 'ywabbbbbbbboy',
 'yoabbbbbbbaoy',
 'yoabbbbbbaawy',
 '.yoabbbbaawy.',
 '.yooaaaaaawy.',
 '..yooaaawwy..',
 '...yyoooyy...',
 '.....yyy.....',
 '.....yoy.....',
 '.....yoy.....',
 '....yyoyy....'
},{y=22,o=21,w=24,a=5,b=3})
ray(5,16,1,-1,10,29) ray(5,17,1,-1,10,24)
ray(15,8,1,1,9,6) ray(15,9,1,1,9,46)
spark(14,7,18)
spark(5,16,29)
spark(24,16,5)
save('D')
