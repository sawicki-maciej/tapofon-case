// Shell in its print frame, mm. Measurements from meshes/01_Dol.obj.
// Distances x, y, z below are local to the nearest corner of the print box.
body_x = 190;       // X=0..190 at the vertical walls.
body_y = 186;       // Y=0..186 at the vertical walls.
seam_z = 75;        // Flat mating face.
wall = 2.4;         // Normal distance between parallel outer and inner facets.
edge_r = 2.35;      // Radius fitted to XZ chords at Y=64.746918.
seam_bevel = 0.35;  // 45 degree chamfer from Z=74.65 to 75, inset 0.35.
xy_cut = 48;        // Sum X+Y on the front left vertical diagonal.
xz_cut = 41;        // Sum X+Z on the left inclined face.
yz_cut = 53;        // Sum Y+Z on the front inclined face.
corner_cut = 105;   // Sum X+Y+Z on the six-sided corner facet.
edge_steps = 19;    // 20 vertices on each 45 degree edge arc.
short_steps = 15;   // 16 vertices from the two-axis normal to the three-axis normal.
long_steps = 23;    // 24 vertices between the axis and three-axis normals.
bevel_rows = 3;     // Z=74.65, 74.76667, 74.88333, 75 on the seam.
bevel_steps = 10;   // Nine interior points at 4.5 degree intervals in each middle row.

// At each junction of three fillets the outer surface is a spherical triangle.
// Order by axis, then diagonal, then the remaining coordinate, e.g. XYZ
// means normals X, X+Y and X+Y+Z. The order also indexes the grid table.
orders = [[0,1,2],[0,2,1],[1,0,2],[1,2,0],[2,0,1],[2,1,0]];
cuts = [yz_cut,xz_cut,xy_cut]; // Pair planes indexed by the missing coordinate.
function reorder(p,order) = [for(i=[0:2]) p[order[0]==i?0:order[1]==i?1:2]];
function reflect_xy(p,quadrant) = [
    quadrant>=2 ? body_x-p.x : p.x, quadrant%2 ? body_y-p.y : p.y, p.z];

// Intersect the three measured planes at a common inward offset. The centres
// of the outer blends use edge_r. The crisp inner vertices use wall.
function junction(order,offset) =
    let(pair=cuts[order[2]])
    reorder([offset,pair+(sqrt(2)-1)*offset,
             corner_cut-pair+(sqrt(3)-sqrt(2))*offset],order);

axis_normal = [1,0,0];
pair_normal = [1,1,0]/sqrt(2);
corner_normal = [1,1,1]/sqrt(3);
function directions(u,v,n) = [
    for(i=[0:n-1]) let(angle=acos(u*v))
        (sin(angle*(1-i/n))*u+sin(angle*i/n)*v)/sin(angle)
];
boundary = concat(directions(axis_normal,pair_normal,edge_steps),
                  directions(pair_normal,corner_normal,short_steps),
                  directions(corner_normal,axis_normal,long_steps));

// Latitude bands measured in the spherical patches. Counts refer to interior
// vertices only. Alternate rows start half a longitude step later. The final
// bands end at the curved boundary and can contain two disjoint runs.
polar_steps = 17;   // Axis and corner poles, 16 rows spaced acos(1/sqrt(3))/17 apart.
pair_rows = 14;     // Pair pole, 13 rows spaced 45/14 degrees apart.
axis_cols = 14;     // Axis pole, 45/14 degrees between points.
pair_cols = 27;     // Pair pole, 90/27 degrees between points.
corner_cols = 18;   // Corner pole, 60/18 degrees between points.
axis_tail = [12,5,2];          // Last three rows end against the side of the patch.
corner_tail = [16,9,6,4,3,1]; // Last six rows next to the axis-to-pair boundary.
pair_tail = [5,3,1];          // Last three rows above the split row.
split_row = 10;               // Tenth pair-pole row has points at both ends.
split_end = 3;                // Last three sites of that row remain occupied.

split_start = [8,9];           // Sites before the gap in the 259 and 260 point grids.

function direction(pole,u,v,theta,phi) =
    pole*cos(theta)+(u*cos(phi)+v*sin(phi))*sin(theta);
function band(grid,i) =
    let(pair=grid==259 || grid==260, axis=grid==195,
        cols=pair?pair_cols:axis?axis_cols:corner_cols,
        half=i%2/2, full=cols-(i%2==0?1:0),
        tail=pair?pair_tail:axis?axis_tail:corner_tail,
        rows=pair?pair_rows:polar_steps, j=i-rows+len(tail),
        count=j<0?full:tail[j], start=axis?full-count:0,
        angle=pair?45:acos(1/sqrt(3)), sweep=pair?90:axis?45:60,
        pole=pair?pair_normal:axis?axis_normal:corner_normal,
        u=pair?[1,-1,0]/sqrt(2):axis?[0,1,0]:[2,-1,-1]/sqrt(6),
        v=pair?[0,0,1]:axis?[0,0,1]:[0,1,-1]/sqrt(2))
    [for(k=[1:full])
        if(pair && i==split_row ? k<=(split_start[grid-259]) || k>full-split_end
                                : k>start && k<=start+count)
            direction(pole,u,v,angle*i/rows,sweep*(k-half)/cols)];

function spherical_patch(grid) =
    let(rows=grid==259 || grid==260?pair_rows:polar_steps,
        interior=[for(i=[1:rows-1]) each band(grid,i)])
    assert(len(interior)==grid) concat(boundary,interior);

function seam_points(order) =
    let(centre=junction(order,edge_r))
    [for(row=[0:bevel_rows]) each let(
        outside=row==0 || row==bevel_rows,
        steps=outside?edge_steps:bevel_steps, inset=seam_bevel*row/bevel_rows)
        [for(i=[(outside?0:1):(outside?steps:steps-1)]) let(a=45*i/steps)
            [centre.x,centre.y,seam_z-seam_bevel+inset] -
            (edge_r-inset)*reorder([cos(a),sin(a),0],order)]];

// A triangle fan supplies computed support points to the built-in 3D hull.
// Only the hull is a solid. No reference triangles or external files are used.
module convex(points) {
    hull() polyhedron(points,[for(i=[1:len(points)-2]) [0,i,i+1]]);
}

module shell(grids) {
    outer = [for(q=[0:3]) each concat(
        [for(i=[0:len(orders)-1]) each let(order=orders[i],centre=junction(order,edge_r))
            [for(n=spherical_patch(grids[q][i]))
                reflect_xy(centre-edge_r*reorder(n,order),q)]],
        [for(order=orders) if(order[2]==2)
            for(p=seam_points(order)) reflect_xy(p,q)])];
    inner = [for(q=[0:3],order=orders) each let(p=junction(order,wall)) concat(
        [reflect_xy(p,q)],order[2]==2?[reflect_xy([p.x,p.y,seam_z],q)]:[])];
    difference() {
        convex(outer);
        convex(inner);
    }
}
