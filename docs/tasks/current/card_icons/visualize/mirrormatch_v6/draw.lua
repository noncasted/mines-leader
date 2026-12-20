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
local function glass()
 stamp(11,1,{
 '......yyy......',
 '...yywwwwwyy...',
 '..ywaaaaaaawy..',
 '.ywabbbbbbbaoy.',
 'ywabbbbbbbbbaoy',
 'ywabbbbbbbbbaoy',
 'ywabbbbbbbbbaoy',
 'ywabbbbbbbbbaoy',
 'ywabbbbbbbbbaoy',
 'yoabbbbbbbbbaoy',
 'yoabbbbbbbbbaoy',
 '.yoabbbbbbbaoy.',
 '..yooaaaaaowy..',
 '...yyoooooyy...',
 '......yoy......',
 '......yoy......',
 '.....yoooy.....',
 '....yyyyyyy....'
 },{w=18,y=23,o=21,a=6,b=4})
end
local function h(x,y,c)
 stamp(x,y,{'.a.a.','aaaaa','aaaaa','.aaa.','..a..'},{a=c})
end
cave(31,32,33)
glass()
card(15,2,0,3,2)
card(3,6,1,28,27)
spark(11,4,36)
save("A")
cave(38,1,2)
card(4,4,1,28,27)
card(19,4,-1,4,3)
ray(15,1,0,1,18,6)
spark(15,6,46)
spark(15,14,46)
save("B")
cave(1,2,31)
glass()
stamp(15,4,{'....w..','...ww..','..ww...','.wwwww.','...ww..','..ww...','.ww....','.w.....'},{w=46})
ray(0,9,1,0,9,5)
ray(4,6,1,0,4,4)
ray(4,12,1,0,4,4)
spark(10,9,46)
spark(21,3,46)
save('C')
cave(25,31,32)
card(5,2,0,33,32)
card(10,4,0,34,32)
card(15,6,0,35,33)
spark(23,9,36)
spark(7,14,36)
save('D')
