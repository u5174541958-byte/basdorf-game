"""East RC. Run from Northern/test_navigation.py with EAST_ONLY=1."""
def views(page,E,OUT,check,errors):
 for b,x,z in [('east2',725,14.18),('east3',1344.4,1052.4),('home',None,None)]:
  page.locator('#'+b).click()
  page.wait_for_function("!busy&&run||document.querySelector('#msg').textContent.includes('Ошибка')",polling=250,timeout=50000)
  r=E('''()=>{const {x,z}=game.p;still();maps.drawMini(true);return [x,z,G.parts.ready(x,z,14),G.surf(x,z),G.solid(x,z),G.gl.getError(),busy]}''')
  check('jump '+b,r[2] and not any(r[4:]) and (x==None or r[:2]==[x,z]),r)
  page.screenshot(path=str(OUT/(b+'.png')))
  E('setPause(true)')
 page.locator('#go').click()
 for name,x,z,dx,dz,dy in [('2-air',750,12,-32,-53,93),('3-air',1340,1070,11,-52,92),('02',500,-45.37,-20,-22,14),('13',500,729.765,-24,-26,20),('23',798,500,18,-20,22),('01',-12,500,11,-21,17),('center',500,500,-26,-55,78),('buffer2',614.4,-14.38,-17,-10,8),('buffer3',614.4,782.18,-16,-15,15)]:
  E("""async ([x,z,dx,dz,dy])=>{await G.parts.settle(x,z,125,()=>{});let y=G.ground(x,z),eye=[x+dx,y+dy,z+dz],d=[x-eye[0],y+1-eye[1],z-eye[2]],l=Math.hypot(...d);G.setActors([]);G.resize(.85);G.frame({p:eye,f:d.map(v=>v/l),fov:rad(58),focus:[x,y,z]},.016)}""",[x,z,dx,dz,dy])
  page.screenshot(path=str(OUT/f'{name}.png'))
  check('render '+name,E('G.gl.getError()===0&&!G.parts.err'))
 check("no JS/WebGL console errors",not errors,errors[:5])
