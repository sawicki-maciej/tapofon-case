include <shell.scad>

// Number of interior vertices on each spherical blend in meshes/01_Dol.obj.
// Rows are front left, rear left, front right, rear right. Columns follow orders.
lower_grids = [
    [195,259,259,259,195,259],
    [214,214,259,259,214,195],
    [259,195,260,195,260,195],
    [260,214,214,214,260,214]
];

// Lower shell features in mm. Locations are in the R1 print frame.
support_start = 55.5;    // X of the left ends of both board supports.
support_end = 144.5;     // X of their right ends.
support_ys = [64.5,112.5]; // Front Y faces of the supports.
support_width = 9;       // Separation of Y faces 64.5 and 73.5.
support_top = 29;        // Upper faces of the two supports.
strap_xs = [60.5,129.5]; // Left edges of rectangular openings on Y=64.5.
strap_width = 11;        // X span of each opening, 60.5..71.5.
strap_z = 22;            // Bottom face of each opening.
strap_top = 25.2;        // Top face of each opening.

lug_ys = [64,122];       // Centres of circles on X=2.75 and 187.25.
lug_width = 15;          // Y extent 56.5..71.5.
lug_inner = 12.3;        // Flat inner face on left lugs.
lug_outer = 2.75;        // Recessed outside face above the step.
lug_base = 60;           // Lowest Z of each lug.
lug_step = 74.5;         // End of contact with the wall.
lug_top = 88;            // Highest Z in the mesh.
screw_z = 81.5;          // Midpoint of circular bore and hexagon.
screw_r = 1.8;           // Circle fit at X=2.75 and X=9.3.
screw_steps = 148;       // Vertices on each circular rim.
nut_start = 9.3;         // X of the flat hexagon floor on the left.
nut_flats = 5.9;         // Z=78.55..84.45 on the hexagon.
nut_sides = 6;           // Six edges on the X=12.3 face.

vent_count = 7;          // Seven separate loops per inclined side.
vent_pitch = 6.8;        // Y distance from first to second opening.
vent_y = 72.6;           // First slot midpoint between Y=70.8 and 74.4.
vent_x = 21;             // Midpoint of X extrema 11.100502..30.899498.
vent_z = xz_cut-vent_x;  // Centre on X+Z=41.
vent_tilt = 45;          // Equal X and -Z spans of the long edges.
vent_length = 28;        // Span projected along (1,0,-1)/sqrt(2).
vent_r = 1.8;            // Half the 3.6 mm slot width.
vent_steps = 74;         // 150 points per slot, two semicircles of 75 points.

loop_start = 123;        // X of left face of the rear cable loop.
loop_width = 14;         // X=123..137.
loop_y = 177.1;          // Y of the projecting face.
loop_z = 56;             // Lowest Z at rear wall.
loop_top = 66;           // Highest Z of the loop.
pass_y = 178.7;          // Front edge of the rectangular passage.
pass_end = 182.5;        // Rear edge of the passage.
pass_z = 58.2;           // Lower passage face.
pass_top = 63.8;         // Upper passage face.
cable_x = 130;           // Centre of the rear cut at the seam.
cable_r = 3.8;           // Circle fit on Y=183.6 and Y=186.
cable_inner_steps = 74;  // Semicircle at the inside face.
cable_outer_steps = 70;  // Chords remaining below Z=74.65 at the outside face.
cable_levels = [75,74.90265,74.80537,74.65]; // Four Z levels along the chamfer intersection.

module board_support(y) {
    difference() {
        translate([support_start,y,wall])
            cube([support_end-support_start,support_width,support_top-wall]);
        for(x=strap_xs)
            translate([x,y,strap_z]) cube([strap_width,support_width,strap_top-strap_z]);
    }
}

module lug(y) {
    difference() {
        translate([0,y-lug_width/2,0]) union() {
            translate([wall,0,lug_base]) cube([lug_inner-wall,lug_width,lug_step-lug_base]);
            translate([lug_outer,0,lug_step]) cube([lug_inner-lug_outer,lug_width,lug_top-lug_step]);
        }
        // Local XY is the YZ plane. One hexagon corner points along +Y.
        translate([lug_outer,y,screw_z]) rotate([90,0,90]) {
            cylinder(r=screw_r,h=lug_inner-lug_outer,$fn=screw_steps);
            translate([0,0,nut_start-lug_outer])
                cylinder(r=nut_flats/(2*cos(180/nut_sides)),h=lug_inner-nut_start,$fn=nut_sides);
        }
    }
}

module vent(y) {
    outline = [for(side=[1,-1],i=[0:vent_steps]) let(a=180*i/vent_steps-90)
        side*[(vent_length/2-vent_r)+vent_r*cos(a),vent_r*sin(a)]];
    // Build the oblique tool in the print frame. Equal integer X/Z travel
    // keeps every side quad planar on the CLI's coordinate grid. The ends
    // of the tool lie outside the wall and do not set the opening dimensions.
    travel = ceil(wall);
    cut = [for(side=[-1,1],p=outline) let(x=p.x*cos(vent_tilt),d=side*travel)
        [vent_x+x+d,y+p.y,vent_z-x+d]];
    convex(cut);
}

module rear_loop() {
    difference() {
        translate([loop_start,loop_y,loop_z])
            cube([loop_width,body_y-wall-loop_y,loop_top-loop_z]);
        translate([loop_start,pass_y,pass_z])
            cube([loop_width,pass_end-pass_y,pass_top-pass_z]);
    }
}

module cable_cut() {
    start = asin(seam_bevel/cable_r);
    inner = [for(i=[0:cable_inner_steps]) let(a=180*i/cable_inner_steps)
        [cable_x+cable_r*cos(a),body_y-wall,seam_z-cable_r*sin(a)]];
    outer = [for(i=[0:cable_outer_steps]) let(a=start+(180-2*start)*i/cable_outer_steps)
        [cable_x+cable_r*cos(a),body_y,seam_z-cable_r*sin(a)]];
    sides = [for(z=cable_levels,sign=[-1,1]) let(drop=seam_z-z)
        [cable_x+sign*sqrt(cable_r*cable_r-drop*drop),body_y-seam_bevel+drop,z]];
    convex(concat(inner,outer,sides));
}

module lower_shell() {
    difference() {
        shell(lower_grids);
        for(i=[0:vent_count-1]) let(y=vent_y+i*vent_pitch) {
            vent(y);
            translate([body_x,0,0]) mirror([1,0,0]) vent(y);
        }
        cable_cut();
    }
    for(y=support_ys) board_support(y);
    for(y=lug_ys) {
        lug(y);
        translate([body_x,0,0]) mirror([1,0,0]) lug(y);
    }
    rear_loop();
}

lower_shell();
