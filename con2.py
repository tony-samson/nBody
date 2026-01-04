from vpython import *

# =====================================
# 1. SCENE SETUP
# =====================================
scene = canvas(
    title='<b>Ultimate Gravity Lab: </b>',
    width=1100,
    height=600,
    background=color.black,
    align='left'
)

# Initial Camera State
initial_cam_pos = vector(0, 90, 0)
scene.camera.pos = initial_cam_pos
scene.camera.axis = vector(0, -90, 0)
G_base = 2.0

# Global Variables
sun_gravity_mult = 1.0
running = True
crashed_planets = [] 

# =====================================
# 2. CELESTIAL BODIES
# =====================================
sun = sphere(pos=vector(0,0,0), radius=4, color=color.yellow, mass=1200, opacity=0.8, emissive=True)

planets = []
planet_data = [
    {'name': 'Orange', 'pos': vector(20,0,0), 'rad': 1.2, 'col': color.orange, 'mass': 60, 'v': vector(0,0,11)},
    {'name': 'Cyan',   'pos': vector(35,0,0), 'rad': 1.5, 'col': color.cyan,   'mass': 100, 'v': vector(0,0,8.5)},
    {'name': 'Red',    'pos': vector(55,0,0), 'rad': 1.3, 'col': color.red,    'mass': 80, 'v': vector(0,0,6.5)}
]

for cfg in planet_data:
    p = sphere(pos=cfg['pos'], radius=cfg['rad'], color=cfg['col'], mass=cfg['mass'], 
                make_trail=True, trail_type="points", interval=10, retain=100)
    p.vel = cfg['v']
    p.gravity_mult = 1.0 
    p.acc = vector(0,0,0)
    p.p_name = cfg['name']
    planets.append(p)

# =====================================
# 3. MISSION OBJECTS
# =====================================
rocket = cone(pos=vector(-999,0,0), axis=vector(1,0,0), radius=0.8, color=color.magenta, visible=False, make_trail=True)
rocket.vel = vector(0,0,0)
rocket_active = False

# Start Point
point_a = sphere(pos=vector(-70, 0, 0), radius=1.5, color=color.green, emissive=True)
label_a = label(pos=point_a.pos + vector(0,3,0), text="START", height=10, color=color.green, box=False)

# Target Point
point_b = sphere(pos=vector(70, 0, 0), radius=1.5, color=color.red, emissive=True)
label_b = label(pos=point_b.pos + vector(0,3,0), text="TARGET", height=10, color=color.red, box=False)

def launch_rocket(evt=None):
    global rocket_active
    rocket.pos = point_a.pos
    rocket.visible = True
    rocket.clear_trail()
    rocket.color = color.magenta
    # Direction is recalculated based on current slider-controlled positions
    direction = norm(point_b.pos - point_a.pos)
    rocket.vel = direction * rocket_speed_slider.value
    rocket.axis = direction * 3
    rocket_active = True

def update_positions(s):
    """Updates the spheres and labels based on the UI sliders"""
    point_a.pos = vector(as_x.value, 0, as_z.value)
    label_a.pos = point_a.pos + vector(0,3,0)
    point_b.pos = vector(ts_x.value, 0, ts_z.value)
    label_b.pos = point_b.pos + vector(0,3,0)

# =====================================
# 4. SPACETIME GRID
# =====================================
grid_range = 70
step = 10 
grid_coords = list(range(-grid_range, grid_range + step, step))
num_lines = len(grid_coords)
h_lines = [curve(color=color.green, radius=0.03) for _ in range(num_lines)]
v_lines = [curve(color=color.green, radius=0.03) for _ in range(num_lines)]

def get_gravity_depth(pos):
    depth = 0
    r_sun = mag(pos - sun.pos)
    if r_sun < 3.0: r_sun = 3.0
    eff_sun_mass = sun.mass * sun_gravity_mult
    depth -= (G_base * eff_sun_mass) / (r_sun * 25)
    for p in planets:
        r = mag(pos - p.pos)
        if r < 1.5: r = 1.5
        eff_mass = p.mass * p.gravity_mult
        depth -= (G_base * eff_mass) / (r * 25)
    return depth

# =====================================
# 5. UI: LIVE DASHBOARD
# =====================================
scene.append_to_caption("<h3>📊 LIVE TELEMETRY</h3>")
telemetry_text = wtext(text="Initializing...")

def update_dashboard():
    stats = "<table><tr><th style='padding:5px'>Body</th><th style='padding:5px'>Velocity</th><th style='padding:5px'>Centrifugal (mv²/r)</th><th style='padding:5px'>Status</th></tr>"
    for p in planets:
        status = "Active"
        if p in crashed_planets: status = "<b style='color:red'>CRASHED</b>"
        v_mag = mag(p.vel)
        r_sun = mag(p.pos - sun.pos)
        if r_sun < 1: r_sun = 1
        f_centri = (p.mass * v_mag**2) / r_sun
        stats += f"<tr><td style='padding:5px; color:{p.p_name.lower()}'><b>{p.p_name}</b></td>"
        stats += f"<td style='padding:5px'>{v_mag:.2f}</td>"
        stats += f"<td style='padding:5px'>{f_centri:.1f}</td>"
        stats += f"<td style='padding:5px'>{status}</td></tr>"
    stats += "</table>"
    telemetry_text.text = stats

# =====================================
# 6. UI: SYSTEM & CAMERA CONTROLS
# =====================================
scene.append_to_caption("\n<hr>")
scene.append_to_caption("<b>⚙️ SYSTEM & CAMERA</b>\n")

def toggle_pause(b):
    global running
    running = not running
    b.text = "Resume" if not running else "Pause"

button(text="Pause", bind=toggle_pause)
scene.append_to_caption("   Time Speed: ")
def set_dt(s): global dt; dt = s.value
slider(min=0.001, max=0.04, value=0.015, length=100, bind=set_dt)

scene.append_to_caption("\n\n")

def change_view(s):
    scene.camera.pos = vector(sx.value, sy.value, sz.value)
    scene.camera.axis = vector(0,0,0) - scene.camera.pos

def reset_view(evt=None):
    sx.value = 0; sy.value = 90; sz.value = 0
    change_view(None)

scene.append_to_caption("Cam X: ")
sx = slider(min=-100, max=100, value=0, length=100, bind=change_view)
scene.append_to_caption(" Cam Y: ")
sy = slider(min=10, max=150, value=90, length=100, bind=change_view)
scene.append_to_caption(" Cam Z: ")
sz = slider(min=-100, max=100, value=0, length=100, bind=change_view)
scene.append_to_caption("  ")
button(text="Reset View", bind=reset_view)

# =====================================
# 7. UI: GRAVITY & MISSION
# =====================================
scene.append_to_caption("\n<hr>")
scene.append_to_caption("<b>🌌 GRAVITY CONTROL</b>\n")

def set_sun_grav(s): global sun_gravity_mult; sun_gravity_mult = s.value
scene.append_to_caption("Sun Gravity: ")
slider(min=0, max=5, value=1, length=200, bind=set_sun_grav)

def set_p1(s): planets[0].gravity_mult = s.value
def set_p2(s): planets[1].gravity_mult = s.value
def set_p3(s): planets[2].gravity_mult = s.value

scene.append_to_caption("\nPlanet Multipliers: ")
scene.append_to_caption("\nOrange: "); slider(min=0, max=5, value=1, length=100, bind=set_p1)
scene.append_to_caption(" Cyan: "); slider(min=0, max=5, value=1, length=100, bind=set_p2)
scene.append_to_caption(" Red: "); slider(min=0, max=5, value=1, length=100, bind=set_p3)

scene.append_to_caption("\n<hr><b>🚀 MISSION CONTROL</b>\n")

# New Position Sliders
scene.append_to_caption("START X: ")
as_x = slider(min=-90, max=-10, value=-70, length=100, bind=update_positions)
scene.append_to_caption(" Z: ")
as_z = slider(min=-50, max=50, value=0, length=100, bind=update_positions)

scene.append_to_caption(" | TARGET X: ")
ts_x = slider(min=10, max=90, value=70, length=100, bind=update_positions)
scene.append_to_caption(" Z: ")
ts_z = slider(min=-50, max=50, value=0, length=100, bind=update_positions)

scene.append_to_caption("\nRocket Launch Speed: ")
rocket_speed_slider = slider(min=5, max=50, value=18, length=150, bind=lambda s:None)
scene.append_to_caption("  ")
button(text="LAUNCH ROCKET", color=color.magenta, bind=launch_rocket)

# =====================================
# 8. PHYSICS LOOP
# =====================================
dt = 0.015
frame_count = 0

while True:
    rate(60)
    if not running: continue

    # A. Collisions (Planet vs Planet)
    for i in range(len(planets)):
        for j in range(i + 1, len(planets)):
            p1 = planets[i]
            p2 = planets[j]
            if p1 in crashed_planets or p2 in crashed_planets: continue
            
            if mag(p1.pos - p2.pos) < (p1.radius + p2.radius):
                crashed_planets.append(p1)
                crashed_planets.append(p2)
                p1.color = color.gray(0.5); p1.vel = vector(0,0,0)
                p2.color = color.gray(0.5); p2.vel = vector(0,0,0)

    # B. Collisions (Planet vs Sun)
    for p in planets:
        if p in crashed_planets: continue
        if mag(p.pos - sun.pos) < (sun.radius + p.radius):
            crashed_planets.append(p)
            p.color = color.gray(0.5); p.vel = vector(0,0,0)

    # C. N-Body Physics
    for p in planets:
        if p in crashed_planets: continue
        p.acc = vector(0,0,0)
        r_sun = sun.pos - p.pos
        eff_sun_mass = sun.mass * sun_gravity_mult
        p.acc += G_base * eff_sun_mass * norm(r_sun) / mag(r_sun)**2
        
        for other in planets:
            if other == p: continue
            r_vec = other.pos - p.pos
            dist = mag(r_vec)
            if dist < 1.0: dist = 1.0
            eff_mass = other.mass * other.gravity_mult
            p.acc += G_base * eff_mass * norm(r_vec) / dist**2

    for p in planets:
        if p not in crashed_planets:
            p.vel += p.acc * dt
            p.pos += p.vel * dt

    # D. Rocket
    if rocket_active:
        total_acc = vector(0,0,0)
        crashed = False
        bodies = [sun] + [p for p in planets if p not in crashed_planets]
        
        for body in bodies:
            r_vec = body.pos - rocket.pos
            dist = mag(r_vec)
            if dist < body.radius + rocket.radius:
                crashed = True; rocket_active = False; rocket.color = color.gray(0.5); break
            
            m_val = body.mass
            if body == sun: m_val *= sun_gravity_mult
            else: m_val *= body.gravity_mult
            total_acc += (G_base * m_val * norm(r_vec)) / dist**2
            
        if not crashed:
            rocket.vel += total_acc * dt
            rocket.pos += rocket.vel * dt
            rocket.axis = norm(rocket.vel) * 2
            if mag(rocket.pos - point_b.pos) < 4.0: rocket.color = color.yellow

    # E. Grid & Dashboard
    if frame_count % 3 == 0:
        for i in range(num_lines):
            h_pts, v_pts = [], []
            for j in range(num_lines):
                ph = vector(grid_coords[i], 0, grid_coords[j])
                ph.y = get_gravity_depth(ph)
                h_pts.append(ph)
                pv = vector(grid_coords[j], 0, grid_coords[i])
                pv.y = get_gravity_depth(pv)
                v_pts.append(pv)
            h_lines[i].clear(); h_lines[i].append(h_pts)
            v_lines[i].clear(); v_lines[i].append(v_pts)
        update_dashboard()
            
    frame_count += 1