// Stand dimensions in mm measured on meshes/04_Stojak10.obj.
span = 98;            // Full distance between outer rail faces.
rail = 18;            // From X=0 to the straight inner wall.
rail_height = 21;     // Z of the slot mouths.
edge_height = 15;     // Upper endpoint of the vertical outside face.
bevel_run = 3.5;      // X at the top of the outer bevel.
bridge_width = 8;     // Y=0..8 on the flat connecting strip.
bridge_height = 5.5;  // Upper plane of that strip.
pitch = 10.5;         // Difference between successive Y mouth coordinates.
lip = 4.6;            // X of the closed end of each slot.
slot_width = 2.25;    // Distance between opposite corners along the inclined floor.
tilt = 10;            // Degrees from vertical, atan(delta Y / delta Z) on a slot wall.
floor_y = 3.9;        // Midpoint of first floor Y=2.79209..5.00791.
floor_z = 6.6;        // Midpoint of floor Z=6.404646..6.795354.
socket_x = 10.5;      // Halfway between X=7.596146 and 13.403854 on the left rail.
socket_depth = 3.8;   // Upper plane of all underside pockets.
socket_r = 0.55;      // Radius fitted to the three circular runs on each side.
mouth_x = 7.596146-socket_r; // Centre from the left tangent at Y=0.
flank_x = 5.240643+socket_r; // Centre from X minimum at the vertical tangent.
flank_y = 8.07283;    // Y at the same tangent.
tip_x = 6.397815;     // Left endpoint of the straight back edge of the socket.
tip_y = 9.23-socket_r;// Its Y minus the end radius.
flank_angle = 16.577823; // Degrees from Y along the long straight socket side.
tip_angle = 45;       // Equal X and Y runs from flank to end fillet.
mouth_steps = 7;      // 8 vertices at the mouth, starting at Y=0.
flank_steps = 26;     // 27 vertices from the long side to the diagonal.
tip_steps = 19;       // 20 vertices between the diagonal and flat end.

function socket_arc(centre,start,finish,n) = [
    for (i=[0:n]) let(a=start+(finish-start)*i/n)
        centre + socket_r*[cos(a),sin(a)]
];

module pocket() {
    side = concat(socket_arc([mouth_x,0],0,flank_angle,mouth_steps),
                  socket_arc([flank_x,flank_y],180+flank_angle,180-tip_angle,flank_steps),
                  socket_arc([tip_x,tip_y],180-tip_angle,90,tip_steps));
    other = [for(i=[len(side)-1:-1:0]) [2*socket_x-side[i].x,side[i].y]];
    linear_extrude(socket_depth) polygon(concat(side,other));
}

module left_rail(length) {
    translate([0,length,0]) rotate([90,0,0]) linear_extrude(length)
        polygon([[0,0],[rail,0],[rail,rail_height],[bevel_run,rail_height],[0,edge_height]]);
}

module stojak(n) {
    // The sample ends at the second pitch in meshes/06_Probka_2_sloty.obj.
    sample_count = 2; // Two slot floors on each rail of 06.
    full_count = 10;  // Ten slot floors on each rail of 04.
    assert(n==sample_count || n==full_count,"Only the two R1 layouts are measured");
    sample = n==sample_count;
    length = pitch*n;
    // Only the front Z=5.5 bridge and front Z=3.8 sockets exist on 06.
    ends = sample ? [0] : [0,length];
    bridges = sample ? [0] : [0,(length-bridge_width)/2,length-bridge_width];
    difference() {
        union() {
            left_rail(length);
            translate([span,0,0]) mirror([1,0,0]) left_rail(length);
            for (y=bridges)
                translate([rail,y,0]) cube([span-2*rail,bridge_width,bridge_height]);
        }
        for (i=[0:n-1])
            translate([lip,floor_y+i*pitch,floor_z]) rotate([-tilt,0,0])
                translate([0,-slot_width/2,0]) cube([span-2*lip,slot_width,rail_height]);
        for (end_y=ends) translate([0,end_y,0]) scale([1,end_y==0?1:-1,1]) {
            pocket();
            translate([span,0,0]) mirror([1,0,0]) pocket();
        }
    }
}
