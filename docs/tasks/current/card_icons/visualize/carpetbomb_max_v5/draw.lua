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
 box(15,11,3,2,23)
 box(16,13,2,2,24)
 box(17,16,2,2,24)
end
local function bombs()
 for j=0,3 do
  box(7+j*3,14,2,2,37)
  pt(8+j*3,13,29)
 end
end
reset()
bombs()
for x=0,31 do for y=0,20 do
 local v=im:getPixel(x,y)
 if v==p[23].rgbaPixel then pt(x,y,28) end
 if v==p[24].rgbaPixel then pt(x,y,30) end
end end
ray(4,4,1,0,6,24)
ray(9,5,0,1,2,24)
pt(17,7,46)
save('A')
reset()
bombs()
stamp(4,1,{'.......oo.....','....oooyyo....','..ooyyyyyoo...','ooyyyyyyooo...','..oooooobbo...','....oobb.bo...'},{o=14,y=18,b=19})
ray(15,5,1,0,4,19)
pt(17,7,46)
save('B')
reset()
for j=0,3 do
 local x=5+4*j
 box(x,15,3,2,28)
 box(x+1,14,2,2,29)
 box(x+1,16,2,2,37)
 pt(x+2,13,30)
end
stamp(15,8,{'....w..','...wyw.','..wyyyw','..oywwo','..ooyyy'},{w=18,y=29,o=28})
pt(17,7,46)
save('C')
reset()
bombs()
stamp(1,2,{'......##.....','...###rr#....','..#rrrrrr#...','.#rraaaar#...','#rraaarr##...','#rarr##......','##...........'},{['#']=19,r=28,a=29})
ray(12,2,1,0,3,18)
pt(17,7,46)
save('D')
