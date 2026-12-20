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
local function reset()
 im:drawImage(Image{fromFile="base.png"})
 for y=10,18 do for x=8,19 do
  local c=im:getPixel(x,y)
  if c==p[42].rgbaPixel then pt(x,y,22) end
  if c==p[43].rgbaPixel then pt(x,y,23) end
  if c==p[44].rgbaPixel then pt(x,y,24) end
 end end
 ray(18,9,1,1,3,23)
 ray(20,7,1,1,3,24)
end
reset()
spark(13,11,24)
ray(8,16,-1,-1,5,24)
ray(8,16,-1,0,6,23)
ray(9,15,0,-1,4,22)
save('A')
reset()
stamp(4,3,{'yy.......','yrrrrrr..','yraaaaar.','yrrrrrrr.','yrrrr....','y........','y........','y........','y........','y........','y........','y........'},{y=22,r=28,a=29})
spark(16,14,24)
save('B')
reset()
for j=0,10 do
 box(7+j,4+j,3,3,37)
end
for j=0,10 do
 pt(8+j,5+j,23)
 pt(9+j,5+j,24)
end
stamp(11,10,{'.ww.....','wwyy....','.wyyy...','..yyyo..','...yyo..','....o...'},{w=18,y=23,o=21})
stamp(3,0,{'...###..','..#yyw#.','.#yo#yw#','#yo#.yo#','#yo##yo#','.oyyyo#.','..ooo#..'},{['#']=19,y=23,o=21,w=18})
spark(14,12,24)
save('C')
reset()
stamp(8,10,{'....wwg......','...wgggg.....','..wgggggg....','.wgggyyyyygg.','wgggwyoyyyygw','gggwyoogyygw.','..wyoogyygw..','...ogyyygw...','....gyygw....','.....ggw.....'},{w=18,g=23,y=22,o=21})
spark(11,12,24)
spark(19,15,24)
save('D')
