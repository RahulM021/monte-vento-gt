import bpy,cv2,numpy as np,sys
im=bpy.data.images.load(sys.argv[1]); im.colorspace_settings.name='Non-Color'; w,h=im.size; b=np.empty(w*h*4,np.float32); im.pixels.foreach_get(b); i=b.reshape(h,w,4)[::-1,:,2::-1]; H=i.shape[0]
print('zenith',i[5].mean(0)[::-1],'h+20',i[int(H*.39)].mean(0)[::-1],'horizon',i[int(H*.49)].mean(0)[::-1],'max',i.max())
e=np.sqrt(np.clip(i/4,0,1)); cv2.imwrite(sys.argv[2],(e*255+.5).astype(np.uint8),[1,90])
t=i*1.0; t=np.clip((t*(2.51*t+.03))/(t*(2.43*t+.59)+.14),0,1)**(1/2.2); cv2.imwrite(sys.argv[3],(t*255).astype(np.uint8),[1,90])
