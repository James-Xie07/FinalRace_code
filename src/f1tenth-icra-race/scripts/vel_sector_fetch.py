import pandas as pd
from scipy.spatial import cKDTree

# File paths
fitted_file = "waypoints/icra_race_2_interactive_width.csv"
updated_widths_file = "waypoints/icra_race_2_updated_widths.csv"
output_file = "waypoints/icra_race_2_fitted_with_velocity_sector.csv"

# Load the data
fitted_df = pd.read_csv(fitted_file, delimiter='; ')
updated_widths_df = pd.read_csv(updated_widths_file, delimiter='; ')

# Extract coordinates
fitted_coords = fitted_df[['x_ref_m', 'y_ref_m']].values
updated_coords = updated_widths_df[['x_ref_m', 'y_ref_m']].values

# Build a KDTree for fast nearest neighbor search
tree = cKDTree(updated_coords)

# Find the nearest neighbors
distances, indices = tree.query(fitted_coords)

# Add velocity and sector from the nearest points
fitted_df['vx_racetraj_mps'] = updated_widths_df.iloc[indices]['vx_racetraj_mps'].values
fitted_df['sector'] = updated_widths_df.iloc[indices]['sector'].values

# Save the updated DataFrame to a new CSV file
fitted_df.to_csv(output_file, index=False)

print(f"Updated file saved to {output_file}")