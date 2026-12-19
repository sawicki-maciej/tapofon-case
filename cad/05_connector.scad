// Double dovetail. All dimensions in mm from meshes/05_Lacznik.obj.
// Both Z planes contain the same 218 XY points. X and Y mirror about mid-span.
width = 10.054552;          // X extrema of the sampled sides.
length = 18;                // Distance between flat Y ends.
thickness = 3.45;           // Separation of the two Z planes.
radius = 0.55;              // Circle fits to waist, shoulder and end, rounded to 0.001.
waist_x = 2.352064-radius;  // X of the left waist at Y=9 minus its radius.
shoulder_x = 0.549992;      // Fitted left shoulder centre. X=0 is on a chord endpoint.
shoulder_y = 1.155103;      // Y of the same centre.
end_x = 1.15509;            // X at the tangent on Y=0, end centre is one radius up.
slope = 17.027228;          // Degrees from Y on (0.024099,1.316158)..(2.327955,8.838943).
bevel = 45;                 // Equal X and -Y spans between the two outer arcs.
waist_steps = 7;            // Half of the 14 chords around the narrow waist.
shoulder_steps = 26;        // 27 vertices from the long side to the bevel.
end_steps = 19;             // 20 vertices from the bevel to the flat end.

function fillet(centre,start,finish,n) = [
    for (i=[0:n]) let(a=start+(finish-start)*i/n)
        centre + radius*[cos(a),sin(a)]
];

module connector() {
    quarter = concat(
        fillet([waist_x,length/2],0,-slope,waist_steps),
        fillet([shoulder_x,shoulder_y],180-slope,180+bevel,shoulder_steps),
        fillet([end_x,radius],180+bevel,270,end_steps));
    // Keep the waist only once per side.
    front = concat(quarter,[for(i=[len(quarter)-1:-1:0]) [width-quarter[i].x,quarter[i].y]]);
    outline = concat(front,[for(i=[len(front)-2:-1:1]) [front[i].x,length-front[i].y]]);
    linear_extrude(thickness) polygon(outline);
}

connector();
