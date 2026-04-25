import emerge as em
import numpy as np
import matplotlib.pyplot as plt


mm = 0.001              # meters per millimeter
model = em.Simulation('PlaneWave', loglevel='DEBUG')

hght = 44 * mm
wdth = 44 * mm
dpt = 100 * mm

# Lets set up our geometry for the simulation
outer_box = em.geo.Cylinder(20*mm,20*mm)
outer_box = em.geo.translate(outer_box,75*mm,0*mm,-10*mm)
cut_box = em.geo.Cylinder(18*mm,17*mm)
cut_box = em.geo.translate(cut_box,75*mm,0*mm,-8.5*mm)
cut_box = em.geo.subtract(outer_box,cut_box)
penetration = em.geo.Cylinder(3.25*mm,15*mm)
penetration = em.geo.translate(penetration,75*mm, 0*mm, -4*mm)
cut_box = em.geo.subtract(cut_box,penetration)
drive_shaft = em.geo.Cylinder(2.5*mm,20*mm)
drive_shaft = em.geo.translate(drive_shaft,75*mm, 0*mm, -2*mm)
cut_box = em.geo.rotate(cut_box,[75*mm,0,0],[0,1,0], 30, degree=True)
drive_shaft = em.geo.rotate(drive_shaft,[75*mm,0*mm,0*mm], [0,1,0], 30, degree=True)

air = em.geo.Box(dpt, hght, wdth,  position=(0, -hght/2, -wdth/2)).background()

model.mw.set_resolution(0.15)
model.commit_geometry()
model.settings.check_ram = False

Titanium = em.Material(1,1,cond=1820000)
Aluminium = em.Material(1,1,cond=35380000)

cut_box.set_material(Aluminium)
drive_shaft.set_material(Titanium)

model.mw.set_frequency(27e9)

model.generate_mesh()
scat = model.mw.bc.ScatteredField(air.boundary(), power_density=13300000) #Translates to roughly 100,000 V/m

scat.set_excitations(0,0,0)

model.view(plot_mesh=True, volume_mesh=False)
model.view(bc=True)
data = model.mw.run_scattered()

model.display.add_object(air)
model.display.animate().add_field(data.field[0].cutplane(1*mm, z=0).scalar('Ez','complex'), symmetrize=True)
heatmap_data = data.field[0].cutplane(1*mm,z=0).E

# This heat map will be the total magnitude of the E-field inside the enclosure
heatmap_data_reduced = np.sqrt(np.power(np.real(heatmap_data[0,:,:]),2) +
                               np.power(np.real(heatmap_data[1,:,:]),2) + np.power(np.real(heatmap_data[2,:,:]),2))


# If you uncomment this, comment plt.show(). Can only have one animation/image at a time with current setup.
#model.display.show()

plt.imshow(heatmap_data_reduced, cmap='autumn', interpolation='nearest')

plt.colorbar()
plt.title("E-field magnitude (V/m)")
plt.show()