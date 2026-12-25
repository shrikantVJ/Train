"""Shared vehicle dimensions so exterior, interior, bogies and runtime line up. Owner: lead. Metres above RAIL TOP. Published figures where known, else approx."""
LHB = dict(
    body_len=23.54, over_couplers=24.0, width=3.24, roof_h=4.039, floor_h=1.303, bogie_centres=14.9, wheelbase=2.56, wheel_d=0.915,
    side_wall_t=0.075, skirt_z=0.95,
    # Sleeper (LSCN, 80 berths): 10 bays. Vestibule + 2 toilets at each end.
    bay_pitch=1.80, bays=10, first_bay_x=-8.10,          # bay centres: x = first_bay_x + i*bay_pitch, i=0..9
    window_w=1.12, window_h=0.68, window_sill=0.78,      # above floor; one opening per bay on BOTH sides, centred on the bay
    door_w=0.72, door_h=1.95, door_x=10.95,              # four body-side doors at x = +-door_x
    # Cross-section: the 6-berth (main) side is on the LEFT (+Y in Blender), the side berths are on the RIGHT (-Y), the aisle runs between.
    aisle_y=(-0.98, -0.40), side_berth_y=(-1.545, -0.98), main_berth_y=(-0.40, 1.545), ceiling_h=2.35,  # above floor
    berth_z=dict(lower=0.45, middle=1.05, upper=1.68, side_lower=0.45, side_upper=1.45), berth_t=0.07)
WAP7 = dict(over_buffers=20.562, body_len=19.28, width=3.152, roof_h=3.85, panto_down_h=4.255, bogie_centres=12.0, wheel_d=1.092, axle_offsets=(-1.85, 0.0, 2.0))
TRACK = dict(gauge=1.676, rail_head_w=0.072, rail_h=0.172, sleeper_len=2.75, sleeper_spacing=0.60, ballast_top_below_rail=0.20, line_spacing=5.3, contact_wire_h=5.6, catenary_h=7.0, mast_d=3.1, mast_spacing=54.0, platform_h=0.76, platform_edge_d=1.68)
