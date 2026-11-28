// 3D Néel skyrmion for the favicon. Render: see tools/favicon/build.sh
#version 3.7;
global_settings { assumed_gamma 1.0 }

camera { orthographic location <0, -12, 10> look_at <0, 0, -0.15> sky z right x*6.7 up y*6.7 }
light_source { <-8, -10, 18> color rgb 1.15 }
light_source { <10, -4, 8> color rgb 0.35 shadowless }
light_source { <0, 12, 10> color rgb 0.25 shadowless }

#declare R0 = 1.45;      // skyrmion radius (theta = pi/2)
#declare W  = 0.55;      // wall width
// colour by m_z: red (down) -> warm white (in-plane) -> light blue (up)
#declare Cw = <1.0,0.93,0.80>; #declare Cd = <0.95,0.16,0.18>; #declare Cu = <0.40,0.70,1.0>;
#macro Col(mz) rgb (Cw + max(-mz,0)*(Cd-Cw) + max(mz,0)*(Cu-Cw)) #end
#macro Arrow(P, M, L, C, H)  // H: head fraction of length
  #local A = P - M*L*0.5;
  #local B = P + M*L*(0.5-H);
  #local T = P + M*L*0.5;
  union {
    cylinder { A, B, L*0.085 }
    sphere { A, L*0.085 }
    cone { B, L*0.21*(0.32+H)/0.64, T, 0 }
    pigment { color C }
    finish { ambient 0.06 diffuse 0.75 specular 0.55 roughness 0.02 phong 0.3 }
  }
#end

// centre + concentric rings
Arrow(<0,0,-0.25>, <0,0,-1>, 1.9, Col(-1), 0.5)
#declare Rings = array[2] { 1.45, 2.85 }
#declare Nums  = array[2] { 8, 8 }
#for (i, 0, 1)
  #declare r = Rings[i];
  #for (k, 0, Nums[i]-1)
    #declare phi = 2*pi*(k+0.5)/Nums[i];
    // theta(r): pi at centre, 0 far away
    #declare th = 2*atan(exp(-(r-R0)/W));
    #declare M = <sin(th)*cos(phi), sin(th)*sin(phi), cos(th)>;
    Arrow(<r*cos(phi), r*sin(phi), 0>, M, 1.35, Col(M.z), 0.32)
  #end
#end
