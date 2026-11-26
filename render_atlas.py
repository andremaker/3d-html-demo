#!/usr/bin/env python3
"""Run inside Blender: blender --background --python render_atlas.py -- model.blend.
Pass the source .blend filename on the command line; edit SETTINGS for poses, cameras or lighting.
No third-party packages outside Blender are required. --plan works in ordinary Python.
"""
from __future__ import annotations
import argparse
import base64
import copy
import fnmatch
import hashlib
import json
import math
import struct
import sys
import zlib
from pathlib import Path


# All render settings and the anatomical head mask are embedded in this script.
SETTINGS = {'source': {'scene': 'ALCHEMIST | corrected eight directions',
            'object': 'SPRITE | straight head -45 test',
            'base_rotation_deg': [0, 0, 0]},
 'head_split': {'mode': 'face_mask',
                'cap': False,
                'mask_data': 'c-rmVi<Y9g5&+Pu|NrS(Bd>s9gMtRw`>s2u+x7t=k4gn00ssI2000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000007`Na<})$A8r8v000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000a096b_-5_N@z3fX0000000000000000000000000000000000000000000000000000000N69a|;;Wkn0KjD<QB(;40000000000000000000000013kN^Mx00000XJe@szIQf&!UO;S0Js+!Xe>Ga001V$001CA4ger)2AJ$%m_a=S0002KLK+4Dz(NlI000000001A;lvsMoa+bxCVPf+fXX{*g$8oq003b15C8!AUNNMsH`LYibxHsL000000Ow<&{a35p*3kg~FvIYbOaK4?kOlyJbsYcz*n7^t{v=fs0s!FMhywslzRH!|cRas2|25YJ0001hT}g!k003~;b6)@e000000001v;Pfp3XPcg2v@&2TRsa(l0001~Pyhe`0N^e1jsO5wI{^SdCKE8p1p^!aCyKR{5>z|`QeXf80NiLA3;>d&Acg}Y2p9tZ<D~8v00000TGD5nEn%t9000p&0Oo1{00000+?zB#09eWe0CQ9T00000wvyEbuy}?sR?|s^2><|K5@t@PJ^~nH_+Xq+RtQ$~Q2>}}1Av(j047lY2=5V30PH@p{`3R%vjC^;+W~nB006+cmKh%aAZ|j02mlBo0Zfs=z^#R#@`Dag+XZxsx<oWyzz72Xm=pkDR)%31z)%eU0001dn<OUy002~Y4vrF`zFG-L_W}T%d4@AH+sT-n`ZNzdo|)ax!y_?yvwRA}jtKPr4EEwI)3~CHve_{(vq7Q@FqQz~004x90002UQkpdLNhKRUkd8G_S3lKtO@=<Wc`OPT0RaGW0002sXGz268Y^>)c~M?_rI=xuX8=Fyt;QYEj#-bn3q`%kw6y(ZcgDl8B?}j=0=Q<+T=d8>^pMS8o_q1}FZulNTVq3v&p#V}X}8K@0=UF@13+abq5L{QoUg_UV<!M$G78R8N9T<mKxF~|5bc2}hwcdg07UR-iswxN0000?zyScj3JL%K08rDyl$EdD(;&lb1O6=Fh1+O-`?dp5pZK)lvlS<oYsli?vM-$+K0GG3U|3NDqqwP9Uus3MMviaHQ{Ja1a`lZP`s3KY@A6@c-Hu!S(ax4CS4QsGjl{GJySmx#YFSmklmMJ*FVP**RbA7|0-E`AR?^|=bn8ue7tMj1j!pKrXFK-z^fzx?)lMhRYJ1tfpBY_tym-m#K0AJ2?(IJ@G>@Z#mTsIcqlwH{k?ULut&2J;3h}#<Id-YM?*u1XhUyq%qe+~UJ47t`UI5YkGOZptdg_}UM;S3@996{Unw6Ge^vqr!yNYZy1ONcw2CRz1UC!%JRsewYFS9n4;^cK<dLF@7Kibp+5HOuMVvs^c^RxT{003aV2uP!xv-gYV6~p$2{)^Vr1;yso-|Iyy>i^Xm05IJH00|Ia8g(iH0HCUDm~xP31Q`nb5dd5|)X3t#A-Qq{mB<CCd#1B;wo}}rwf%i=tSFwHFYePf+(I=+?^$fr_Wf9x#Pv7)>+WM$-o|dnyUE60w~9Mv7%%Q28=sBMVj}oqOXfKfTHc&GVr5aqWN-sk4EIU}0HE%8P22_?*|z}fkjw>Y8~clYYv0QE<D0P9hEWPkOm$13XV6Um0Q@$hbGo+Z8UR4{3jhG1q7<>x0Dj*SffS^sv-Mydd^|M|DsKWx1ONcjbpQa_T>wB*0-(J4Y;z~z_qxDsPmE}9ft#ag*a24($#-@vJ{k;iajqH7W<;FfO2%Ozg<B@Zx_|pNnGu(`%#+EA*%kl*0010E0uKNH0D!xa9lSuoQhxQ6HCpeZ?>cFdU*3<cU$kk?bD!I}{_p*x-6KXV00000;I}TCYVWSMl*K+qo@jT+`;x=4vLa*cST_N>5ilqL0GK-nz5oCK0DwbTp9Ts1?Y)LRL_Gljz!V+fIOu!P<Nj5@a`RPAFVs5pFMwD9005{z>Gb&jwuDdQinq<t=~bo{0N?7@k@Zr^&{{POs;yPZ8#Ei%bP~EJ0015<m?Aa+<c<J#&4Nn18kH<f0ssJ*C;}kiWWWV|4gheQ&{yb;U~|v*clkN2V{PC7!~p=+$1KW*la9i}MZCKUb+-?^tkl_8hS@suM@@P4p2KGJ?@(SqJeMkE<goouuWR3H^uV9B`R^y}b|l&zEB9jEX0^K!0xSRkFl#j(064?&bnJ&HXBDkT+~$2EB*7qnxv0#7ItKv2onvJO1`P%P00000fR1%4OI!d3A^2wKpd7ehsOfM401|8f96O;r&(t#yeJ@o;?m}>d7Kok<z)-3G1mFUroiah@0$C02*=ij=ICIPY^&W~_05IRWU<@P96QrsJV794m006{Q0000008k|h0DzS|FunsA_l*+jlY{R-qdQbzsJpT%2LKSQuABiq{dVc;pt=G8047WTfU`h=uSMR<1<bbr003kS0RRAi`>r`U&Hw;_IUWFTvvaeSbES{}oO{2Pf}t)X`v2qbiY`)$;g|l&+XJqZkNq98MY(D3$A7b%(_F{!kEHo7x$~x2n-6VDKD$R}KlkOa?aQZszwEa&i;`}i*py%v1v@<yIbU8GzgsrQu7(a9(bR=uZ$~wxJCH-WEn4uGH+t!qu5KwCKCIulG|6H6s^HU@(RL5RkFzhC?XHJzJGN{>JaxE}(YfuAMnl2IPdUCEqbSXd?Reou?Qs}&<uM+VvhUrCLplE$<3Zt=&TnD&K1j?+T>$_9V7dq^TgF}~t|2{GqzlWHiSF;kGR4M3-R3=Tz=3P@-J>7(>fYAft*^MPU)SA7xlB|pyDltt<a^5u@2}>3QqE6fj_QZd5Jc7hAY=r<Bn<dYq@+**004j~i3Wh``|0V)-Feveb`BUW?!F**qswh+tZ?}OsjArs7^Oh3st*Hz3d0aZ0RZq;zD7X-0000000007@U05~3~vAcaFP^93U@D*_;KjqO1*P)oz^TGczcQ1ndaU;5FvHV&cjA@|HSZXcd6UBMoWttuUwL$Ed%!(l_mpI{4v%von`Z!zSlHE1c?j)000000QRuvOthz`<cIg1RqSV~Aum?{Bh$fzQ?+5`0qGnu0Ki$d003-B7AYbCWGVna+8e;M2W}SvID9G)0AQj60000000000007_P6yUR*IIPUk761SM0AQO>Z-Rd9qIpU?M-~r13U4kW_;||nufzLxe~6ivjW(coZFXDq^!Mh!Ar%P#0C4m)(RnToH2?r&SWXyAJ1_tM0Kkn%7s_)200<=k04WCm0088wO^f+O4Sw@)0002M%v>5I{{R300Dx1I$pru-EBB6tZV(UU{%`dhN<My9qcCqWfC2y@bcQ=lfE-o;006iXsQ})pH%R&c0000`ng8F0YrhqDp`GHI*~<36$^x#k_@F56vvQ>5V0{x(1OV0N8a6z4+O4n6y|kH{$2&Fuk9=`WqbMIAK4X4U=QrZ<x?C~sUjAzgpZ)yF2aE#Q?MjxPSbWapicsaY^p}jv$hpf$y?5AGY;v23D}T?v>?hk<?#*0j_pjJ8{$>;zmW6j+TTh?1E%v<TR`kUpegHt;2>@h(0l<V50001Ffq{6V*_LM-F2B!Lwmpu#v1crvV0(1Wm{HvRwLh6P+7I7$UgmFV)legfvo?Rb&BfWh`APLJ-|$6+=s$8=E=Z(vY%nP-1pqJukT?a<)z{MdO57mw06rfhB8tldjn-@X#@k*VCo{BW00000s8j_>d#fP;U}YZw%o;Bf3yi+Pp1-OyWxeT6W}3YY!rXnc=HGLAbq8%zF9Ev!zZ+wDTS-8+1pxCXgB<_}EJO`d7L@`30ARij0DuJx;V%FH00000oJ;oqu(|Bo%jrEA;N%K@K>f|xIluq_03bWCG9yr=1uFZ(a`yKM$;^29yt(~)DwD|#MJ{xmtKr}^_g=~F_h@#rJho+dN~ZI*E@{4xi9K6^3@1&eHaCup#>c1OpszvW+8OiDyxtfBoHP6zI=N|AmpR|hMSqvRg&uT8-*)lfF+=wb0IqTfaO{GO!hj2ArROsyMWUtnp?uYJ{WG?%cf8JW4|$@Te>MPcbodVd07oy39l7Ra(GCCr005|lTrmJxq~oG7o?-w10A5TRYzhDX0DNQG`)Y-H^h0^eqnX9NcjnKd8)dmVyz><Ju*ud{8zwK@_2yJheO23`wA;8(XQCSEl{iUtQ^o**@EW*FK2Fh?SaQZeT-g9%WHImoTYI`@-M>ALs5`f4+ynM!1w4MvqfSVOmCu@XD<}ODQoi{&fc+ycMFn7@D~|)f=lP8J=Qsa*eq|o^nP(}f{NZu=L2)1SzTb)f^7d^ROwvqw06=6Bld~Hl`_n6o)Bpeg0B{Nx-T(jqVCPx3lVLwE6>!44mIwGsj)?Le)o^ky`ml19@r%aLUwE*;5@CA_!s3d4YuZls2XpD~#ow~~#CWlRS7@<0F38hu{ZKRXRLnJbKwMREpl$90fD9CXfE+HgtZ?F%HAyNKD<a!=N!JPhaH=Vo!vg4u0csD>6p8xK)Ps0=_V@DW7k&QPBm@8eu8~}FBmlVJ@OqhXyT3@od#~DUXH+c!004kfsPmiBm)H$(4l;l^2LN#|0078QfQb~kOE^g%y1WICd(}Rk63u;90RX_<5&!^8O8hQuZ7Kus;V`Q>0Klvm%xQtE4ORwP46C~}^}U*mUK6t>FeITL27tQ-Im#I=49t-L00000fD!8fpzUXSNqcLI0Du_)d=g|U0suh%-b4X7fA^?o1^~eP6bo3G1zx4YbF6?%cB*30Q}p|hG5cUlZ&DfE|5of<dt-vfzuo(HKdp=Veo_#-hNk)qu^|A6O99LS3@z#o03b910V;suU&(;jp3?`~N(%Ey00000000000002SoL~+B0Khe8uu2R*ZbksOkP9D-yT2OH6+Hj|06?`Q1syV3Vz_b316{BNuHFIw002};{s#b{x+SEW7pm%I;S&G=0001>Wvv4M0N}3)Q*HA%6FJ~YeJoC4R_6fy8UO$wYk?^)@OJm9C;-6R#1sPn1D)XwfXW721%hZ0@gV>JVCn}T!Gdv76$JnQ000000M5th5&!@I0000000000000000000000000000000000000000000000000000000Kra;m0000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000Ko440fm32tN'},
 'contacts': {'head': {'local': [0, 0.003, 0.835]}},
 'poses': {'body': [{'name': 'idle', 'frame': 1}], 'head': [{'name': 'neutral', 'frame': 1}]},
 'angles': {'horizontal_deg': [0, 45, 90, 135, 180, 225, 270, 315],
            'head_elevations_deg': [-45, 0, 45, 90]},
 'camera': {'raw_size': [128, 128],
            'ortho_scale': 1.4037309885025024,
            'body_elevation_deg': 22.5,
            'body_target': [0, 0, 0.4299192428588867],
            'distance': 5.35},
 'render': {'engine': 'BLENDER_EEVEE', 'supersample': 4},
 'lighting': {'replace_lights': True,
              'world_strength': 0.12,
              'exposure': 0,
              'lights': [{'name': 'key',
                          'position': [-3.0872464, -3.9330535, 2.7],
                          'target': [0, 0, 0.5],
                          'strength': 9,
                          'color': [1, 0.9, 0.78]},
                         {'name': 'fill',
                          'position': [4, -2, 3],
                          'target': [0, 0, 0.5],
                          'strength': 0.9,
                          'color': [0.6, 0.72, 1]},
                         {'name': 'rim',
                          'position': [3, 2, 4],
                          'target': [0, 0, 0.5],
                          'strength': 0.8,
                          'color': [0.66, 0.78, 1]}],
              'contrast_curve': [[0, 0], [0.2, 0.12], [0.65, 0.88], [0.88, 0.98], [1, 1]]},
 'atlas': {'padding_px': 2, 'filename': 'alchemist_parts'},
 'output': 'atlas-output',
 'save_prepared_scene': True,
 'neck': {'segments': 48,
          'center_y': 0.003,
          'rings': [[0.763, 0.033, 0.045],
                    [0.781, 0.035, 0.04],
                    [0.798, 0.035, 0.033],
                    [0.811, 0.034, 0.029],
                    [0.828, 0.031, 0.027],
                    [0.839, 0.029, 0.025]],
          'skin_color_srgb': [0.4941, 0.2157, 0.0784],
          'roughness': 0.72}}

# PNG packing uses the original 8-bit pixels, without a color-space round trip.
def read_png(path):
    data = Path(path).read_bytes()
    if data[:8] != b'\x89PNG\r\n\x1a\n':
        raise ValueError(f'Not a PNG: {path}')
    offset, compressed, ancillary = 8, bytearray(), []
    while offset < len(data):
        length = struct.unpack_from('>I', data, offset)[0]
        tag, payload = data[offset+4:offset+8], data[offset+8:offset+8+length]
        crc = struct.unpack_from('>I', data, offset+8+length)[0]
        if zlib.crc32(tag + payload) & 0xffffffff != crc:
            raise ValueError(f'PNG checksum failure: {path}')
        if tag == b'IHDR':
            width, height, depth, color, compression, filtering, interlace = struct.unpack('>IIBBBBB', payload)
            if (depth, color, compression, filtering, interlace) != (8, 6, 0, 0, 0):
                raise ValueError('Expected a non-interlaced, 8-bit RGBA PNG')
        elif tag == b'IDAT':
            compressed.extend(payload)
        elif tag in (b'sRGB', b'gAMA', b'cHRM', b'iCCP'):
            ancillary.append((tag, payload))
        offset += length + 12
    raw = zlib.decompress(compressed)
    stride, pixels, previous = width * 4, bytearray(), bytearray(width * 4)
    if len(raw) != height * (stride + 1):
        raise ValueError('Invalid PNG scanline length')
    for y in range(height):
        start = y * (stride + 1)
        kind, row = raw[start], bytearray(raw[start+1:start+1+stride])
        for i in range(stride):
            a, b = (row[i-4] if i >= 4 else 0), previous[i]
            c = previous[i-4] if i >= 4 else 0
            if kind == 1: predictor = a
            elif kind == 2: predictor = b
            elif kind == 3: predictor = (a + b) // 2
            elif kind == 4:
                p = a + b - c
                distances = (abs(p-a), abs(p-b), abs(p-c))
                predictor = (a, b, c)[distances.index(min(distances))]
            elif kind == 0: predictor = 0
            else: raise ValueError(f'Unsupported PNG filter {kind}')
            row[i] = (row[i] + predictor) & 255
        pixels.extend(row)
        previous = row
    return width, height, pixels, ancillary


def write_png(path, width, height, pixels, ancillary=()):
    def chunk(tag, payload):
        return struct.pack('>I', len(payload)) + tag + payload + struct.pack('>I', zlib.crc32(tag+payload) & 0xffffffff)
    if len(pixels) != width * height * 4:
        raise ValueError('Pixel buffer size does not match PNG dimensions')
    data = b'\x89PNG\r\n\x1a\n' + chunk(b'IHDR', struct.pack('>IIBBBBB', width, height, 8, 6, 0, 0, 0))
    for tag, payload in ancillary:
        data += chunk(tag, payload)
    raw = b''.join(b'\0' + bytes(pixels[y*width*4:(y+1)*width*4]) for y in range(height))
    data += chunk(b'IDAT', zlib.compress(raw, 9)) + chunk(b'IEND', b'')
    Path(path).write_bytes(data)


def alpha_bounds(width, height, pixels):
    visible = [i for i in range(width*height) if pixels[i*4+3] != 0]
    if not visible:
        raise ValueError('Empty render: check part selection, camera and pose')
    xs, ys = [i % width for i in visible], [i // width for i in visible]
    return min(xs), min(ys), max(xs)+1, max(ys)+1


def crop_frame(width, height, pixels, padding):
    x0, y0, x1, y1 = alpha_bounds(width, height, pixels)
    if x0 == 0 or y0 == 0 or x1 == width or y1 == height:
        raise ValueError('Visible pixels touch the raw render boundary; increase camera.raw_size and ortho_scale proportionally')
    w, h = x1-x0+2*padding, y1-y0+2*padding
    result = bytearray(w*h*4)
    for y in range(y1-y0):
        a = ((y+y0)*width+x0)*4
        b = ((y+padding)*w+padding)*4
        result[b:b+(x1-x0)*4] = pixels[a:a+(x1-x0)*4]
    return w, h, result, [x0-padding, y0-padding]


def requests(config):
    angles = config['angles']['horizontal_deg']
    elevations=config['angles']['head_elevations_deg']
    if len(set(elevations))!=len(elevations):raise ValueError('Duplicate head elevations')
    raw=config['camera']['raw_size']
    if len(raw)!=2 or raw[0]!=raw[1] or raw[0]<1:raise ValueError('camera.raw_size must be a positive square canvas')
    if config['camera']['ortho_scale']<=0:raise ValueError('ortho_scale must be positive')
    if len(set(angles)) != len(angles):
        raise ValueError('Duplicate horizontal angles')
    for part in ('body', 'head'):
        poses = config['poses'][part]
        if len({p['name'] for p in poses}) != len(poses):
            raise ValueError(f'Duplicate {part} pose names')
        for pose in poses:
            elevations = [config['camera']['body_elevation_deg']] if part == 'body' else config['angles']['head_elevations_deg']
            for elevation in elevations:
                if not -90 <= elevation <= 90:
                    raise ValueError('Elevation must be between -90 and +90 degrees')
                overhead = part == 'head' and elevation == 90
                row = f'{part}/{pose["name"]}/{elevation}'
                for angle in ([None] if overhead else angles):
                    key = f'{part}__{pose["name"]}__a{angle if angle is not None else "top"}__e{elevation}'
                    if any(c in key for c in '/\\') or '..' in key:
                        raise ValueError('Pose names may not contain path components')
                    yield dict(id=key, part=part, pose=pose['name'], pose_settings=pose,
                               azimuth_deg=angle, elevation_deg=elevation,
                               view='overhead' if overhead else 'directional', row=row)


def atomic_json(path, data):
    path = Path(path)
    temporary = path.with_suffix(path.suffix+'.tmp')
    temporary.write_text(json.dumps(data, indent=2)+'\n')
    temporary.replace(path)


def pack(records, output, config):
    padding = config['atlas']['padding_px']
    if not isinstance(padding, int) or padding < 0:
        raise ValueError('padding_px must be a non-negative integer')
    entries, rows, color_chunks = [], [], None
    for record in records:
        width, height, pixels, chunks = read_png(record['raw_png'])
        w, h, cropped, offset = crop_frame(width, height, pixels, padding)
        if color_chunks is None: color_chunks = chunks
        elif chunks != color_chunks: raise ValueError('Frame PNG color profiles differ')
        entry = {k: record[k] for k in ('id', 'part', 'pose', 'azimuth_deg', 'elevation_deg', 'view')}
        entry.update(size=[w,h], raw_size=[width,height], crop_origin_in_raw=offset,
                     alpha_rect=[padding,padding,w-2*padding,h-2*padding],
                     origin=[record['origin_raw'][i]-offset[i] for i in (0,1)],
                     contacts={name:[point[i]-offset[i] for i in (0,1)] for name,point in record['contacts_raw'].items()},
                     origin_blender_world=record['origin_blender_world'],
                     contacts_blender_world=record['contacts_blender_world'])
        entries.append((entry, cropped))
        if not rows or rows[-1]['key'] != record['row']:
            rows.append(dict(key=record['row'], indices=[], width=0, height=0))
        row = rows[-1]
        row['indices'].append(len(entries)-1)
        row['width'] += w
        row['height'] = max(row['height'], h)
    if not entries: raise ValueError('No frames selected')
    atlas_w, atlas_h = max(r['width'] for r in rows), sum(r['height'] for r in rows)
    atlas = bytearray(atlas_w*atlas_h*4)
    y = 0
    for row in rows:
        x = 0
        for index in row['indices']:
            entry, pixels = entries[index]
            w, h = entry['size']
            entry['rect'] = [x,y,w,h]
            for line in range(h):
                start = ((y+line)*atlas_w+x)*4
                atlas[start:start+w*4] = pixels[line*w*4:(line+1)*w*4]
            x += w
        row['y'] = y
        y += row['height']
    filename = config['atlas'].get('filename', 'atlas')
    write_png(output/(filename+'.png'), atlas_w, atlas_h, atlas, color_chunks or ())
    frames=[]
    for entry,_ in entries:
        x,y,w,h=entry['rect']
        frame=dict(part=entry['part'],pose=entry['pose'],angle=entry['azimuth_deg'],
                   vertical_angle=entry['elevation_deg'],
                   rect=[x+padding,y+padding,w-2*padding,h-2*padding],
                   origin=[value-padding for value in entry['origin']])
        if entry['contacts']:
            frame['contacts']={name:[value-padding for value in point] for name,point in entry['contacts'].items()}
        frames.append(frame)
    manifest=dict(frames=frames)
    target=output/(filename+'.json');temporary=target.with_suffix('.json.tmp')
    lines=['{', '  "frames": [']
    lines.extend('    '+json.dumps(frame,separators=(',', ': '))+(',' if i<len(frames)-1 else '') for i,frame in enumerate(frames))
    temporary.write_text('\n'.join(lines+['  ]','}'])+'\n');temporary.replace(target)
    return manifest


# bpy is imported only by the renderer, so planning/packing can run in regular Python.
def enum_set(owner, name, value):
    prop = owner.bl_rna.properties[name]
    advertised = [item.identifier for item in prop.enum_items]
    try:
        setattr(owner, name, value)
    except (TypeError, ValueError) as exc:
        raise ValueError(f'{name}={value!r}; advertised values: {advertised}; {exc}') from exc


def prepare_scene(config):
    import bpy
    import numpy as np
    from mathutils import Matrix, Vector
    source = config['source']
    path = Path(source['blend_file']).expanduser().resolve()
    if not path.is_file(): raise ValueError(f'Missing source blend: {path}')
    with bpy.data.libraries.load(str(path), link=True) as (available, imported):
        if source['scene'] not in available.scenes: raise ValueError(f'Scene not found: {source["scene"]}')
        imported.scenes = [source['scene']]
    original = imported.scenes[0]
    scene = original.copy()
    scene.name = 'ATLAS | scripted render'
    bpy.context.window.scene = scene
    # Flatten object links into a dedicated scene so visibility changes never affect the source.
    for collection in list(scene.collection.children): scene.collection.children.unlink(collection)
    for ob in list(scene.collection.objects): scene.collection.objects.unlink(ob)
    mapping = {}
    for old in original.objects:
        new = old.copy()
        if old.type in ('LIGHT','CAMERA','ARMATURE'): new.data = old.data.copy()
        scene.collection.objects.link(new)
        mapping[old.name] = new
    for old in original.objects:
        new = mapping[old.name]
        if old.parent and old.parent.name in mapping: new.parent = mapping[old.parent.name]
        for mod in new.modifiers:
            if mod.type == 'ARMATURE' and mod.object and mod.object.name in mapping:
                mod.object = mapping[mod.object.name]
    for old in original.objects:
        new=mapping[old.name]
        owners=[new]+(list(new.pose.bones) if new.type=='ARMATURE' else [])
        for owner in owners:
            for constraint in owner.constraints:
                for name in ('target','pole_target'):
                    target=getattr(constraint,name,None)
                    if target and target.name in mapping:setattr(constraint,name,mapping[target.name])
        if new.animation_data:
            for driver in new.animation_data.drivers:
                for variable in driver.driver.variables:
                    for target in variable.targets:
                        if target.id and isinstance(target.id,bpy.types.Object) and target.id.name in mapping:
                            target.id=mapping[target.id.name]
    model = mapping[source['object']]
    model.data = model.data.copy()
    if 'base_rotation_deg' in source:
        enum_set(model, 'rotation_mode', 'XYZ')
        model.rotation_euler = [math.radians(v) for v in source['base_rotation_deg']]
        bpy.context.view_layer.update()
    split = config['head_split']
    mesh = model.data
    count = len(mesh.vertices)
    if split['mode'] == 'plane':
        co = np.empty(count*3, dtype=np.float32)
        mesh.vertices.foreach_get('co', co)
        normal = np.array(split.get('normal',[0,0,1]), dtype=float)
        if np.linalg.norm(normal) == 0: raise ValueError('Split plane needs a nonzero normal')
        values = (co.reshape(-1,3)-np.array(split['point'])) @ normal
    elif split['mode'] == 'face_mask':
        values=np.zeros(count,dtype=np.float32)
    elif split['mode'] == 'vertex_mask':
        mask=np.load(Path(split['mask_file']).expanduser())
        if mask.shape!=(count,):raise ValueError('Head vertex mask does not match the source mesh')
        values=np.where(mask,1.,-1.)
    elif split['mode'] == 'vertex_group':
        group = model.vertex_groups.get(split['group'])
        if not group: raise ValueError(f'Missing head vertex group {split["group"]}')
        values = np.array([sum(g.weight for g in v.groups if g.group == group.index) for v in mesh.vertices])-split.get('threshold',.5)
    else: raise ValueError('head_split.mode must be plane, vertex_group or vertex_mask')
    loop_vertices = np.empty(len(mesh.loops), dtype=np.int32)
    mesh.loops.foreach_get('vertex_index',loop_vertices)
    starts = np.empty(len(mesh.polygons),dtype=np.int32)
    totals = np.empty(len(mesh.polygons),dtype=np.int32)
    mesh.polygons.foreach_get('loop_start',starts)
    mesh.polygons.foreach_get('loop_total',totals)
    flags = np.add.reduceat(values[loop_vertices],starts)/totals >= 0
    if split['mode']=='face_mask':
        flags=(np.frombuffer(zlib.decompress(base64.b85decode(split['mask_data'])),dtype=np.uint8).astype(bool)
               if 'mask_data' in split else np.load(Path(split['mask_file']).expanduser()).astype(bool))
        if flags.shape!=(len(mesh.polygons),):raise ValueError('Head face mask does not match source mesh')
    if not flags.any() or flags.all(): raise ValueError('Split must produce both a head and a body')
    attribute = mesh.attributes.get('atlas_head') or mesh.attributes.new('atlas_head','BOOLEAN','FACE')
    attribute.data.foreach_set('value', flags.tolist())
    head = model.copy()
    scene.collection.objects.link(head)
    model.name, head.name = 'ATLAS | body', 'ATLAS | head'
    for ob, invert in ((model,False),(head,True)):
        group = bpy.data.node_groups.new(ob.name+' visibility','GeometryNodeTree')
        group.interface.new_socket(name='Geometry',in_out='INPUT',socket_type='NodeSocketGeometry')
        group.interface.new_socket(name='Geometry',in_out='OUTPUT',socket_type='NodeSocketGeometry')
        inp = group.nodes.new('NodeGroupInput'); out = group.nodes.new('NodeGroupOutput')
        named = group.nodes.new('GeometryNodeInputNamedAttribute'); enum_set(named,'data_type','BOOLEAN')
        named.inputs['Name'].default_value = 'atlas_head'
        selection = named.outputs['Attribute']
        if invert:
            opposite = group.nodes.new('FunctionNodeBooleanMath'); enum_set(opposite,'operation','NOT')
            group.links.new(selection,opposite.inputs[0]); selection = opposite.outputs[0]
        delete = group.nodes.new('GeometryNodeDeleteGeometry'); enum_set(delete,'domain','FACE')
        group.links.new(inp.outputs['Geometry'],delete.inputs['Geometry'])
        group.links.new(selection,delete.inputs['Selection'])
        group.links.new(delete.outputs['Geometry'],out.inputs['Geometry'])
        modifier = ob.modifiers.new('Atlas independent part','NODES'); modifier.node_group = group
    if split.get('cap',False):
        # Close only the interface between complementary masks, not unrelated mesh holes.
        import bmesh
        edges=np.empty(len(mesh.loops),dtype=np.int32);mesh.loops.foreach_get('edge_index',edges)
        selected=np.repeat(flags,totals)
        head_counts=np.bincount(edges[selected],minlength=len(mesh.edges))
        body_counts=np.bincount(edges[~selected],minlength=len(mesh.edges))
        shared=(head_counts>0)&(body_counts>0)
        if split['mode']=='plane':
            edge_vertices=np.empty(len(mesh.edges)*2,dtype=np.int32)
            mesh.edges.foreach_get('vertices',edge_vertices)
            edge_vertices=edge_vertices.reshape(-1,2)
            near_plane=(abs(values[edge_vertices])<split.get('cap_band_local',.006)).all(axis=1)
            shared|=(head_counts==1)&near_plane
        interface=np.flatnonzero(shared)
        if len(interface):
            bm=bmesh.new();vertices={}
            for ei in interface:
                a,b=mesh.edges[int(ei)].vertices
                for i in (a,b):
                    if i not in vertices:vertices[i]=bm.verts.new(mesh.vertices[i].co)
                try:bm.edges.new((vertices[a],vertices[b]))
                except ValueError:pass
            bmesh.ops.remove_doubles(bm,verts=list(bm.verts),dist=split.get('cap_weld_distance',.0003))
            result=bmesh.ops.holes_fill(bm,edges=[e for e in bm.edges if e.is_wire or e.is_boundary],sides=0)
            normal=Vector(split.get('normal',[0,0,1]))
            bm.normal_update()
            for face in result['faces']:
                if face.normal.dot(normal)>0:face.normal_flip()
            if split.get('cap_strategy','boundary')=='convex':
                # Generated meshes often have disconnected UV seams, so no closed
                # topological loop exists. A planar hull gives a reliable cut seal.
                n=normal.normalized();u=n.orthogonal().normalized();v=n.cross(u)
                origin=Vector(split['point'])
                points=sorted(set((round((vert.co-origin).dot(u),8),round((vert.co-origin).dot(v),8)) for vert in bm.verts))
                def cross(a,b,c):return (b[0]-a[0])*(c[1]-a[1])-(b[1]-a[1])*(c[0]-a[0])
                lower=[];upper=[]
                for point in points:
                    while len(lower)>=2 and cross(lower[-2],lower[-1],point)<=0:lower.pop()
                    lower.append(point)
                for point in reversed(points):
                    while len(upper)>=2 and cross(upper[-2],upper[-1],point)<=0:upper.pop()
                    upper.append(point)
                hull=lower[:-1]+upper[:-1]
                if len(hull)<3:raise ValueError('Head interface cannot form a cap')
                bm.clear();face=bm.faces.new([bm.verts.new(origin+u*x+v*y) for x,y in hull]);bm.normal_update()
                if face.normal.dot(normal)>0:face.normal_flip()
                bmesh.ops.triangulate(bm,faces=[face])
            elif result['faces']:bmesh.ops.triangulate(bm,faces=list(result['faces']))
            cap_mesh=bpy.data.meshes.new('ATLAS | neck interface cap');bm.to_mesh(cap_mesh);bm.free()
            if not cap_mesh.polygons:raise ValueError('Cannot cap the chosen head boundary; use a cleaner split mask')
            material=bpy.data.materials.new('ATLAS | neck cut surface');material.use_nodes=True
            bsdf=next(n for n in material.node_tree.nodes if n.type=='BSDF_PRINCIPLED')
            bsdf.inputs['Base Color'].default_value=split.get('cap_color_linear',[.08,.025,.009,1])
            bsdf.inputs['Roughness'].default_value=.9
            # Small indirect-light floor keeps the cut surface readable from below.
            if bsdf.inputs.get('Emission Color'):
                bsdf.inputs['Emission Color'].default_value=split.get('cap_color_linear',[.08,.025,.009,1])
                bsdf.inputs['Emission Strength'].default_value=.15
            cap_mesh.materials.append(material)
            cap=bpy.data.objects.new('ATLAS | neck cap source',cap_mesh)
            # Dependency-only source object: the cap belongs to the head's joined geometry.
            group=head.modifiers[-1].node_group
            info=group.nodes.new('GeometryNodeObjectInfo');enum_set(info,'transform_space','ORIGINAL')
            info.inputs['Object'].default_value=cap
            join=group.nodes.new('GeometryNodeJoinGeometry');out=next(n for n in group.nodes if n.type=='GROUP_OUTPUT')
            previous=out.inputs['Geometry'].links[0].from_socket
            group.links.new(previous,join.inputs['Geometry']);group.links.new(info.outputs['Geometry'],join.inputs['Geometry'])
            group.links.new(join.outputs['Geometry'],out.inputs['Geometry'])
            print('Closed neck interface:',len(cap_mesh.polygons),'faces',flush=True)
    root = bpy.data.objects.new('ATLAS | direction',None);scene.collection.objects.link(root)
    # Rotate all actor roots about the body's Blender origin, leaving lights/camera fixed.
    pivot = model.matrix_world.translation.copy();root.location = pivot
    bpy.context.view_layer.update()
    actor_objects = [o for o in scene.objects if o.type not in ('LIGHT','CAMERA') and o != root]
    for ob in actor_objects:
        if ob.parent not in actor_objects:
            matrix = ob.matrix_world.copy();ob.parent = root;ob.matrix_world = matrix
    allowed = {model,head}
    for ob in actor_objects:
        if ob.type == 'MESH' and ob not in allowed: ob.hide_render = True
    if original.camera: scene.camera = mapping[original.camera.name]
    else:
        camera = bpy.data.objects.new('ATLAS | camera',bpy.data.cameras.new('ATLAS | camera'))
        scene.collection.objects.link(camera);scene.camera=camera
    camera = scene.camera
    if camera.animation_data: camera.animation_data_clear()
    enum_set(camera.data,'type','ORTHO')
    camera.data.ortho_scale = config['camera']['ortho_scale']
    camera.data.shift_x=camera.data.shift_y=0
    scene.render.resolution_x,scene.render.resolution_y=config['camera']['raw_size']
    scene.render.resolution_percentage=100
    scene.render.pixel_aspect_x=scene.render.pixel_aspect_y=1
    scene.render.use_border=False;scene.render.use_compositing=False;scene.render.use_sequencer=False
    scene.render.film_transparent=True
    enum_set(scene.render,'engine',config['render']['engine'])
    enum_set(scene.render.image_settings,'file_format','PNG')
    enum_set(scene.render.image_settings,'color_mode','RGBA')
    enum_set(scene.render.image_settings,'color_depth','8')
    scene.render.use_file_extension=True
    if hasattr(scene.render,'use_motion_blur'):scene.render.use_motion_blur=False
    if config['lighting'].get('replace_lights',True):
        for ob in list(scene.objects):
            if ob.type=='LIGHT':scene.collection.objects.unlink(ob)
        for light in config['lighting']['lights']:
            data=bpy.data.lights.new('ATLAS | '+light['name'],'SUN');data.energy=light['strength'];data.color=light['color'];data.angle=math.radians(light.get('angle_deg',3.724))
            ob=bpy.data.objects.new(data.name,data);scene.collection.objects.link(ob)
            ob.location=light['position'];ob.rotation_euler=(Vector(light.get('target',[0,0,.5]))-ob.location).to_track_quat('-Z','Y').to_euler()
    scene.world = original.world.copy() if original.world else bpy.data.worlds.new('ATLAS | world')
    scene.world.use_nodes=True
    background=next(n for n in scene.world.node_tree.nodes if n.type=='BACKGROUND')
    background.inputs['Strength'].default_value=config['lighting']['world_strength']
    if 'world_color' in config['lighting']:background.inputs['Color'].default_value=(*config['lighting']['world_color'],1)
    if 'exposure' in config['lighting']:scene.view_settings.exposure=config['lighting']['exposure']
    for name in ('view_transform','look'):
        if name in config['lighting']:enum_set(scene.view_settings,name,config['lighting'][name])
    if 'gamma' in config['lighting']:scene.view_settings.gamma=config['lighting']['gamma']
    if 'contrast_curve' in config['lighting']:
        scene.view_settings.use_curve_mapping=True
        curve=scene.view_settings.curve_mapping.curves[3]
        while len(curve.points)>2:curve.points.remove(curve.points[-2])
        points=config['lighting']['contrast_curve']
        curve.points[0].location=points[0];curve.points[-1].location=points[-1]
        for point in points[1:-1]:curve.points.new(*point)
        scene.view_settings.curve_mapping.update()
    add_body_neck(config,model)
    bpy.context.view_layer.update()
    return scene,model,head,root,mapping


def add_body_neck(config,body):
    """Complete neck geometry on body and add its depth holdout for head renders."""
    import bpy
    settings=config.get('neck')
    if not settings:return
    segments=settings.get('segments',48);rings=settings['rings'];center_y=settings.get('center_y',.003)
    vertices=[];faces=[]
    for z,rx,ry in rings:
        for j in range(segments):
            a=2*math.pi*j/segments;vertices.append((rx*math.cos(a),center_y+ry*math.sin(a),z))
    for row in range(len(rings)-1):
        for j in range(segments):
            k=(j+1)%segments;faces.append((row*segments+j,row*segments+k,(row+1)*segments+k,(row+1)*segments+j))
    faces.append(tuple(reversed(range(segments))))
    faces.append(tuple((len(rings)-1)*segments+j for j in range(segments)))
    mesh=bpy.data.meshes.new('ATLAS | completed neck');mesh.from_pydata(vertices,[],faces);mesh.update()
    for face in mesh.polygons:face.use_smooth=len(face.vertices)==4
    material=bpy.data.materials.new('ATLAS | neck skin');material.use_nodes=True
    bsdf=next(n for n in material.node_tree.nodes if n.type=='BSDF_PRINCIPLED')
    def linear(c):return c/12.92 if c<=.04045 else ((c+.055)/1.055)**2.4
    bsdf.inputs['Base Color'].default_value=(*[linear(c) for c in settings['skin_color_srgb']],1)
    bsdf.inputs['Roughness'].default_value=settings.get('roughness',.72)
    mesh.materials.append(material)
    source=bpy.data.objects.new('ATLAS | neck surface source',mesh)
    group=body.modifiers[-1].node_group;out=next(n for n in group.nodes if n.type=='GROUP_OUTPUT')
    previous=out.inputs['Geometry'].links[0].from_socket
    info=group.nodes.new('GeometryNodeObjectInfo');enum_set(info,'transform_space','ORIGINAL');info.inputs['Object'].default_value=source
    join=group.nodes.new('GeometryNodeJoinGeometry');group.links.new(previous,join.inputs['Geometry']);group.links.new(info.outputs['Geometry'],join.inputs['Geometry'])
    holdout=bpy.data.materials.new('ATLAS | neck occlusion holdout');holdout.use_nodes=True
    nodes=holdout.node_tree.nodes;nodes.clear();shader=nodes.new('ShaderNodeHoldout');output=nodes.new('ShaderNodeOutputMaterial');holdout.node_tree.links.new(shader.outputs[0],output.inputs['Surface'])
    set_material=group.nodes.new('GeometryNodeSetMaterial');set_material.inputs['Material'].default_value=holdout;group.links.new(join.outputs[0],set_material.inputs['Geometry'])
    switch=group.nodes.new('GeometryNodeSwitch');enum_set(switch,'input_type','GEOMETRY')
    group.links.new(join.outputs[0],switch.inputs['False']);group.links.new(set_material.outputs[0],switch.inputs['True']);group.links.new(switch.outputs[0],out.inputs['Geometry'])
    body['atlas_occlusion_switch']=switch.name


def set_head_occlusion(body,enabled):
    name=body.get('atlas_occlusion_switch')
    if name:
        body.modifiers[-1].node_group.nodes[name].inputs['Switch'].default_value=bool(enabled)
        body.hide_render=False


def downsample_rgba(width,height,pixels,factor):
    """Premultiplied-alpha area filter; keep the original world-to-pixel scale."""
    import numpy as np
    if factor==1:return width,height,pixels
    if width%factor or height%factor:raise ValueError('Supersample dimensions must divide exactly')
    w,h=width//factor,height//factor
    rgba=np.frombuffer(pixels,dtype=np.uint8).reshape(height,width,4).astype(np.float32)/255
    alpha=rgba[:,:,3:4];premult=rgba[:,:,:3]*alpha
    a=alpha.reshape(h,factor,w,factor,1).mean(axis=(1,3))
    color=premult.reshape(h,factor,w,factor,3).mean(axis=(1,3))
    straight=np.divide(color,a,out=np.zeros_like(color),where=a>0)
    result=np.concatenate([straight,a],axis=2)
    result=np.rint(np.clip(result,0,1)*255).astype(np.uint8)
    result[result[:,:,3]==0,:3]=0
    return w,h,result.tobytes()


def point_world(spec, model, mapping):
    import bpy
    from mathutils import Vector
    if 'world' in spec:return Vector(spec['world'])
    ob = mapping[spec['object']] if 'object' in spec else model
    local = Vector(spec.get('local',[0,0,0]))
    if 'bone' in spec:
        return ob.matrix_world @ ob.pose.bones[spec['bone']].matrix @ local
    return ob.matrix_world @ local


def render_records(config, output, selected, resume=True):
    import bpy
    from mathutils import Vector
    from bpy_extras.object_utils import world_to_camera_view
    scene,body,head,root,mapping=prepare_scene(config)
    factor=config['render'].get('supersample',1)
    if not isinstance(factor,int) or factor<1:raise ValueError('supersample must be a positive integer')
    base_width,base_height=config['camera']['raw_size']
    scene.render.resolution_x=base_width*factor;scene.render.resolution_y=base_height*factor
    cache='.render_cache';cache.mkdir(parents=True,exist_ok=True)
    source=Path(config['source']['blend_file']).resolve()
    mask=config.get('head_split',{}).get('mask_file')
    mask_digest=hashlib.sha256(Path(mask).read_bytes()).hexdigest() if mask else ''
    fingerprint=hashlib.sha256((json.dumps(config,sort_keys=True)+str(source.stat().st_mtime_ns)+mask_digest+hashlib.sha256(Path(__file__).read_bytes()).hexdigest()).encode()).hexdigest()
    root_rotation=root.rotation_euler.copy()
    base_head=head.matrix_basis.copy()
    rig=mapping.get(config['source'].get('rig'))
    for request in selected:
        png=cache/(request['id']+'.png');sidecar=png.with_suffix('.json')
        if resume and png.is_file() and sidecar.is_file():
            record=json.loads(sidecar.read_text())
            if record.get('fingerprint')==fingerprint:
                read_png(png);print('Reused',request['id'],flush=True);yield record;continue
        pose=request['pose_settings']
        if pose.get('action'):
            if not rig:raise ValueError('A pose action requires source.rig')
            action=bpy.data.actions.get(pose['action'])
            if not action:raise ValueError(f'Missing action {pose["action"]}')
            rig.animation_data_create();rig.animation_data.action=action
            if hasattr(action,'slots') and action.slots:rig.animation_data.action_slot=action.slots[0]
        scene.frame_set(pose.get('frame',1))
        root.rotation_euler=root_rotation
        root.rotation_euler.z-=math.radians(request['azimuth_deg'] or 0)
        head.matrix_basis=base_head
        body.hide_render=request['part']!='body';head.hide_render=request['part']!='head'
        set_head_occlusion(body,request['part']=='head')
        bpy.context.view_layer.update()
        origin=body.matrix_world.translation.copy()
        contacts={name:point_world(spec,body,mapping) for name,spec in config['contacts'].items()}
        if request['part']=='head':
            origin=contacts['head'].copy()
            # Camera elevation is separate from a named head expression/pose.
            if pose.get('rotation_deg'):
                from mathutils import Matrix,Euler
                rotation=Euler([math.radians(v) for v in pose['rotation_deg']],'XYZ').to_matrix().to_4x4()
                orientation=head.matrix_world.to_quaternion().to_matrix().to_4x4()
                rotation=orientation@rotation@orientation.inverted()
                head.matrix_world=Matrix.Translation(origin)@rotation@Matrix.Translation(-origin)@head.matrix_world
                bpy.context.view_layer.update()
            target=origin;frame_contacts={}
        else:
            target=Vector(config['camera']['body_target']);frame_contacts=contacts
        elevation=math.radians(request['elevation_deg']);distance=config['camera'].get('distance',5.35)
        scene.camera.location=target+Vector((0,-distance*math.cos(elevation),distance*math.sin(elevation)))
        scene.camera.rotation_euler=(math.pi/2-elevation,0,0)
        bpy.context.view_layer.update()
        def project(point):
            p=world_to_camera_view(scene,scene.camera,point)
            return [float(p.x*base_width),float((1-p.y)*base_height)]
        record={k:request[k] for k in ('id','part','pose','azimuth_deg','elevation_deg','view','row')}
        record.update(raw_png=str(png),fingerprint=fingerprint,origin_raw=project(origin),
                      contacts_raw={name:project(p) for name,p in frame_contacts.items()},
                      origin_blender_world=list(origin),contacts_blender_world={name:list(p) for name,p in frame_contacts.items()})
        render_path=png if factor==1 else png.with_name(png.stem+'.hires.png')
        scene.render.filepath=str(render_path)
        bpy.ops.render.render(write_still=True)
        width,height,pixels,chunks=read_png(render_path)
        if factor>1:
            width,height,pixels=downsample_rgba(width,height,pixels,factor)
            write_png(png,width,height,pixels,chunks)
        crop_frame(width,height,pixels,config['atlas']['padding_px'])
        atomic_json(sidecar,record)
        print('Rendered',request['id'],flush=True)
        yield record
    if config.get('save_prepared_scene'):
        body.hide_render=head.hide_render=False
        set_head_occlusion(body,False)
        root.rotation_euler=root_rotation
        head.matrix_basis=base_head
        bpy.context.view_layer.update()
        bpy.data.libraries.write(str(output/'parts.blend'),{scene},compress=True)


def main(argv=None):
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('blend_file',help='Source Blender model/studio .blend filename')
    parser.add_argument('--output')
    parser.add_argument('--only',help='Frame ID glob, e.g. head__neutral__a315__e45')
    parser.add_argument('--plan',action='store_true',help='List requests without importing Blender or rendering')
    parser.add_argument('--no-resume',action='store_true')
    parser.add_argument('--ui-async',action='store_true',help='Run using Blender UI timers; progress.json records completion or errors')
    parser.add_argument('--fill-strength',type=float)
    parser.add_argument('--key-strength',type=float)
    parser.add_argument('--world-strength',type=float)
    args=parser.parse_args(argv)
    path=Path(__file__).resolve();config=copy.deepcopy(SETTINGS)
    config['source']['blend_file']=str(Path(args.blend_file).expanduser().resolve())
    for name,value in [('fill',args.fill_strength),('key',args.key_strength)]:
        if value is not None:
            light=next((l for l in config['lighting']['lights'] if l['name']==name),None)
            if light is None:raise ValueError(f'No {name} light configured')
            light['strength']=value
    if args.world_strength is not None:config['lighting']['world_strength']=args.world_strength
    selected=[r for r in requests(config) if not args.only or fnmatch.fnmatchcase(r['id'],args.only)]
    if not selected:raise ValueError('No frames match the requested selection')
    if args.plan:
        print(json.dumps([{k:v for k,v in r.items() if k!='pose_settings'} for r in selected],indent=2));return
    destination=Path(args.output or config.get('output','generated'))
    if not destination.is_absolute():destination=path.parent/destination
    destination=destination.resolve();destination.mkdir(parents=True,exist_ok=True)
    if args.ui_async:
        import bpy, traceback
        iterator=iter(render_records(config,destination,selected,not args.no_resume))
        completed=[]
        progress=destination/'progress.json'
        atomic_json(progress,dict(status='running',completed=0,total=len(selected)))
        def advance():
            try:
                record=next(iterator);completed.append(record)
                atomic_json(progress,dict(status='running',completed=len(completed),total=len(selected),last_frame=record['id']))
                return .1
            except StopIteration:
                try:
                    result=pack(completed,destination,config)
                    atomic_json(progress,dict(status='complete',completed=len(completed),total=len(selected)))
                except Exception:
                    atomic_json(progress,dict(status='failed',completed=len(completed),total=len(selected),error=traceback.format_exc()))
                    traceback.print_exc()
                return None
            except Exception:
                atomic_json(progress,dict(status='failed',completed=len(completed),total=len(selected),error=traceback.format_exc()))
                traceback.print_exc();return None
        previous=bpy.app.driver_namespace.get('atlas_job_callback')
        if previous and bpy.app.timers.is_registered(previous):bpy.app.timers.unregister(previous)
        bpy.app.driver_namespace['atlas_job_callback']=advance
        bpy.app.timers.register(advance,first_interval=.2)
        return
    records=list(render_records(config,destination,selected,not args.no_resume))
    manifest=pack(records,destination,config)
    print(f'Saved {len(records)} frames: {destination}',flush=True)

if __name__=='__main__':
    main(sys.argv[sys.argv.index('--')+1:] if '--' in sys.argv else sys.argv[1:])
