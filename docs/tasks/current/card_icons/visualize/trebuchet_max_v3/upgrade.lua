local p = "./"
for j,num in ipairs({23,12,25,31}) do
 local sprite=Sprite(32,21)
 sprite.cels[1].image=Image{fromFile=p.."base"..num..".png"}
 local im=sprite.cels[1].image
 local orig=im:clone()
 local function shot(x,y)
  for a=0,6 do for b=0,8 do
    local c=orig:getPixel(a,b)
    if c~=orig:getPixel(8,1) and b<7 then im:drawPixel(x+a,y+b,c) end
  end end
 end
 if j==1 then shot(6,3)
 elseif j==2 then shot(4,5) shot(9,0)
 elseif j==4 then shot(5,5) end
 sprite:saveCopyAs(p..string.char(64+j)..".png")
 sprite:close()
end
