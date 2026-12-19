// Display ring, mm. Measurements in meshes/03_Pierscien.obj, centred on (36,36).
flange_r = 36;      // Half the X span at Z=0.
flange_h = 1.6;     // Second loop of radius 36.
collar_r = 32.9;    // Outer radius between the step and the top.
bore_r = 30.8;      // Inner loop at Z=0.
aperture_r = 26;    // Inner arcs on the top face.
height = 14.1;      // Highest Z.
shelf_z = 11.6;     // Bottom of the two aperture arcs.
relief_z = 10.7;    // Horizontal ledges at the four cut corners.
half_width = 11.5;  // X=24.5 and 47.5, relative to centre.
half_length = 30.5; // Y=5.5 and 66.5, relative to centre.
round_steps = 148;  // Vertices on each full circle, including the bore at Z=0.
side_steps = 28;    // Bore from +X to the first X cut at the shelf.
corner_steps = 6;   // Chords along each Z=10.7 ledge.
end_steps = 7;      // Chords across each short arc between the ledges.
lip_steps = 53;     // 54 vertices per uninterrupted aperture arc.

function polar(r,a) = [r*cos(a), r*sin(a)];
function arc(r,a,b,n) = [for (i=[0:n-1]) polar(r,a+(b-a)*i/n)];
function at_z(p,z) = [p.x,p.y,z];
function opposite(p) = [-p.x,-p.y,p.z];

a = acos(half_width/bore_r);
b = asin(half_length/bore_r);
c = acos(half_width/aperture_r);

// The top cut includes the two straight ends and two circular sides.
function end_point(p,x) = [x,p.y];
function lip_arc(start,sign) = concat(
    [end_point(polar(aperture_r,start-c),sign*half_width)],
    [for(i=[1:lip_steps-1]) polar(aperture_r,start-c+2*c*i/lip_steps)],
    [end_point(polar(aperture_r,start+c),sign*half_width)]);
function opening() = concat(
    lip_arc(0,1),
    [[half_width,half_length],[-half_width,half_length]],
    lip_arc(180,-1),
    [[-half_width,-half_length],[half_width,-half_length]]);

// The bore has different tessellations at its two ends. Join each half
// from the X axis towards Y. The short centre arc has one extra chord.
module stepped_bore() {
    half_base = round_steps/2;
    left = side_steps;
    right = left + corner_steps + end_steps;
    half_top = right + corner_steps + side_steps;
    assert(half_top == half_base+1);
    chords = concat(arc(bore_r,0,a,side_steps), arc(bore_r,a,b,corner_steps),
                 arc(bore_r,b,180-b,end_steps), arc(bore_r,180-b,180-a,corner_steps),
                 arc(bore_r,180-a,180,side_steps));
    rim = [for(i=[0:half_top-1]) let(p=chords[i])
        i==left ? end_point(p,half_width) :
        i==right+corner_steps ? end_point(p,-half_width) :
        i==left+corner_steps || i==right ? [p.x,half_length] : p];
    function in_ledge(i) = (left<=i && i<=left+corner_steps)
                        || (right<=i && i<=right+corner_steps);
    upper = [for (i=[0:half_top-1]) at_z(rim[i],in_ledge(i)?relief_z:shelf_z)];
    // Extra points per ledge, in perimeter order at shelf height, then floor.
    corners = [for (i=[left,right]) each let(p=[i==left?half_width:-half_width,half_length])
        [at_z(rim[i],shelf_z), at_z(p,shelf_z), at_z(rim[i+corner_steps],shelf_z),
         at_z(p,relief_z)]];
    points = concat([for(p=arc(bore_r,0,360,round_steps)) at_z(p,0)],
                    upper,[for(p=upper) opposite(p)],corners,[for(p=corners) opposite(p)]);
    function base(i) = i % round_steps;
    function top(i) = round_steps + (i % (2*half_top));
    function extra(j) = round_steps + 2*half_top + 4*j;
    function wall(h) = let(lo=h*half_base, hi=h*half_top, mid=half_base/2)
        concat([for(i=[0:half_base-1]) each let(
            u=base(lo+i), v=base(lo+i+1), t=hi+i+(i<mid?0:1),
            s=top(t), e=top(t+1))
            (i<mid ? [[u,v,e],[u,e,s]] : [[u,v,s],[v,e,s]])],
            [[base(lo+mid),top(hi+mid+1),top(hi+mid)]]);
    function ledge(j) = let(i=floor(j/2)*half_top+(j%2==0?left:right),
                             k=i+corner_steps, t=extra(j), f=t+3)
        concat([[top(i-1),top(i),t],[top(i),f,t+1,t],
                [f,top(k),t+2,t+1],[top(k),top(k+1),t+2]],
               [for(s=[i:k-1]) [f,top(s),top(s+1)]]);
    cap = [for(h=[0,1],i=[0:half_top-1]) each
        let(t=extra(2*h+(i==left?0:1)))
        (i==left || i==right ? [t,t+1,t+2] : in_ledge(i) ? [] : [top(h*half_top+i)])];
    // Faces above use the right-hand rule. OpenSCAD expects clockwise winding.
    faces = concat([[for(i=[round_steps-1:-1:0]) i]],wall(0),wall(1),
                   [for(j=[0:3]) each ledge(j)],[cap]);
    polyhedron(points,[for(face=faces) [for(i=[len(face)-1:-1:0]) face[i]]],convexity=6);
}

module ring() {
    translate([flange_r,flange_r,0]) difference() {
        union() {
            cylinder(r=flange_r,h=flange_h,$fn=round_steps);
            cylinder(r=collar_r,h=height,$fn=round_steps);
        }
        stepped_bore();
        path = opening();
        n = len(path);
        polyhedron([for(z=[shelf_z,height],p=path) at_z(p,z)],
                   concat([[for(i=[0:n-1]) i],[for(i=[2*n-1:-1:n]) i]],
                          [for(i=[0:n-1]) let(j=(i+1)%n) [i,i+n,j+n,j]]),convexity=4);
    }
}

ring();
