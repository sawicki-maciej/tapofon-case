include <shell.scad>
use <01_lower.scad> // Shares the mirrored cable cut. Import modules only.

// All measurements in mm from meshes/02_Gora.obj, open side up.
// The same planes, wall offsets, edge radii and arc counts as 01 were measured.
// Interior grid counts differ. Order matches shell.scad, starting at low X/Y.
upper_grids = [
    [214,214,195,195,214,259],
    [195,195,195,259,259,259],
    [214,214,214,214,260,260],
    [214,259,214,260,260,195]
];

display_x = 95;         // Centre between X=61.7 and 128.3.
display_z = 26.5;       // Midpoint of Z extrema on the outer inclined plane.
display_r = 33.3;       // Radius fitted in X and (Y+Z)/sqrt(2).
display_steps = 148;    // Vertices on each circular rim.
incline = 45;           // Equal Y and Z runs of both inclined faces.

exhaust_count = 9;      // Separate loops in Y+Z=53.
exhaust_x = 67.8;       // First slot centre between X=65.9 and 69.7.
exhaust_pitch = 6.8;    // Distance between successive slot centres.
exhaust_mid = 26.5;     // Y=Z at each midpoint on the inclined face.
exhaust_length = 35;    // Extent along (0,1,-1)/sqrt(2), -17.5..17.5.
exhaust_r = 1.9;        // Half of the X span of each slot.
exhaust_steps = 74;     // 150 points per loop, 75 on each rounded end.
travel = ceil(wall);    // Whole mm beyond the wall, see the planar tool in 01.

hole_ys = [64,122];     // Bore centres on X=0 and X=190.
hole_z = 68.5;          // Halfway between Z=66.7 and 70.3.
hole_r = 1.8;           // Circle fit in the side wall planes.
hole_steps = 148;       // Points per side-wall rim.

rail_xs = [66.75,118.75]; // Lower X values of the two rectangles on Z=2.4.
rail_width = 4.5;       // X=66.75..71.25 on the first rib.
rail_start = 81;        // Low Y end face.
rail_end = 105;         // High Y end face.
rail_top = 11;          // Upper Z plane.
window_start = 89.9;    // Low Y edge of the rectangular passage.
window_end = 96.1;      // High Y edge of the passage.
window_z = 4;           // Bottom of the passage.
window_top = 6.4;       // Top of the passage.

engraving = 0.5;        // Depth from the bed to the flat recessed surfaces.
frame_x = [54.7,135.3]; // Fitted arc centres at the ends of the horizontal runs.
frame_y = [68.7,117.3]; // Fitted arc centres at the ends of the vertical runs.
frame_outer_r = 4.2;    // X=50.5 to first corner centre.
frame_inner_r = 3;      // X=51.7 to the same centre.
frame_steps = 37;       // 38 vertices on each quarter circle.

left_head = [85.5,99];  // Circle fit to the left head in the Z=0.5 plane.
right_head = [101,96];  // Circle fit to the other head.
head_r = 4;             // Common fitted radius.
head_steps = 126;       // 127 vertices along each uninterrupted arc.
stem_offset = 1.5;      // X distance from head centre to inner stem edge.
stem_end = 1;           // Y offset from centre to the short horizontal return.
beam_inner = [88,85];   // Y of the lower edge at X=89.5 and 102.5 in print view.
beam_outer = [84,80];   // Y of the upper edge at X=87 and 105.

module display_cut() {
    centre_y = body_y-yz_cut+display_z;
    // Keep the tool above the bed at its lowest point, clear of the face.
    // The integer travel avoids splitting coplanar chord walls at Z=0.
    outside = floor(display_z-display_r*cos(incline));
    convex([for(d=[-outside,travel],i=[0:display_steps-1])
        let(a=i*360/display_steps,s=display_r*sin(a)*cos(incline))
        [display_x+display_r*cos(a),centre_y+s-d,display_z+s+d]]);
}

module exhaust(x) {
    convex([for(d=[-travel,travel],side=[1,-1],i=[0:exhaust_steps])
        let(a=180*i/exhaust_steps,
            s=side*(exhaust_length/2-exhaust_r+exhaust_r*sin(a))*cos(incline))
        [x+exhaust_r*cos(a),exhaust_mid+s+d,exhaust_mid-s+d]]);
}

module reader_rail(x) {
    difference() {
        translate([x,rail_start,wall]) cube([rail_width,rail_end-rail_start,rail_top-wall]);
        translate([x,window_start,window_z])
            cube([rail_width,window_end-window_start,window_top-window_z]);
    }
}

function frame(r) = [for(q=[0:3],i=[0:frame_steps])
    let(a=90*(q+i/frame_steps),x=frame_x[q==0 || q==3?1:0],y=frame_y[q<2?1:0])
    [x+r*cos(a),y+r*sin(a)]];

function head(centre) = [
    for(i=[0:head_steps]) let(start=-acos(stem_offset/head_r),
        finish=-asin(stem_end/head_r)-360,a=start+(finish-start)*i/head_steps)
        centre+head_r*[cos(a),sin(a)]
];

module marking() {
    note = concat(head(right_head),
        [[right_head.x+head_r,right_head.y-stem_end],
         [right_head.x+head_r,beam_outer[1]],[left_head.x+stem_offset,beam_outer[0]]],
        head(left_head),
        [[left_head.x+head_r,left_head.y-stem_end],
         [left_head.x+head_r,beam_inner[0]],[right_head.x+stem_offset,beam_inner[1]]]);
    linear_extrude(engraving) {
        difference() {
            polygon(frame(frame_outer_r));
            polygon(frame(frame_inner_r));
        }
        polygon(note);
    }
}

module notched_shell() {
    // At X=130 the seam has the same 3.8 radius, 74/70 chords and four
    // levels as 01. Cut in that frame to preserve the two short bevel edges
    // through the Boolean operation. Reflect the result into the 02 print frame.
    opposite_y = [1,0,3,2]; // Front and rear exchange places on both sides.
    translate([0,body_y,0]) mirror([0,1,0]) difference() {
        shell([for(i=opposite_y) upper_grids[i]]);
        cable_cut();
    }
}

module upper_shell() {
    difference() {
        notched_shell();
        display_cut();
        for(i=[0:exhaust_count-1]) exhaust(exhaust_x+i*exhaust_pitch);
        for(y=hole_ys)
            translate([-travel,y,hole_z]) rotate([90,0,90])
                cylinder(r=hole_r,h=body_x+2*travel,$fn=hole_steps);
        marking();
    }
    for(x=rail_xs) reader_rail(x);
}

upper_shell();
