import streamlit as st
import numpy as np
import matplotlib.pyplot as plt
import matplotlib.patches as patches
from matplotlib.animation import FuncAnimation
import io

# Page configuration
st.set_page_config(
    page_title="Random Walker Visualization",
    page_icon="🚶",
    layout="wide"
)

st.title("🚶 Random Walker Visualization")
st.markdown("Experiment with random walkers on a 1x1 cell grid")

# Sidebar controls
st.sidebar.header("Controls")

# User inputs
num_walkers = st.sidebar.slider(
    "Number of Walkers",
    min_value=1,
    max_value=50,
    value=5,
    step=1
)

num_iterations = st.sidebar.slider(
    "Number of Iterations",
    min_value=1,
    max_value=200,
    value=50,
    step=1
)

grid_size = st.sidebar.slider(
    "Grid Size (cells)",
    min_value=5,
    max_value=50,
    value=20,
    step=1
)

show_paths = st.sidebar.checkbox("Show Paths", value=True)
show_trails = st.sidebar.checkbox("Show Trails", value=True)
animation_speed = st.sidebar.slider(
    "Animation Speed (ms)",
    min_value=50,
    max_value=500,
    value=100,
    step=50
)

# Random walker class
class RandomWalker:
    def __init__(self, grid_size, walker_id):
        self.grid_size = grid_size
        self.walker_id = walker_id
        # Start at center of grid
        self.x = grid_size // 2
        self.y = grid_size // 2
        self.path = [(self.x, self.y)]
        
    def step(self):
        # Random direction: up, down, left, right
        direction = np.random.choice(['up', 'down', 'left', 'right'])
        
        if direction == 'up' and self.y < self.grid_size - 1:
            self.y += 1
        elif direction == 'down' and self.y > 0:
            self.y -= 1
        elif direction == 'left' and self.x > 0:
            self.x -= 1
        elif direction == 'right' and self.x < self.grid_size - 1:
            self.x += 1
        
        self.path.append((self.x, self.y))
        return (self.x, self.y)

# Initialize walkers
@st.cache_data
def simulate_walkers(num_walkers, num_iterations, grid_size):
    walkers = [RandomWalker(grid_size, i) for i in range(num_walkers)]
    
    for _ in range(num_iterations):
        for walker in walkers:
            walker.step()
    
    return walkers

# Visualization function
def plot_walkers(walkers, grid_size, show_paths, show_trails, iteration=None):
    fig, ax = plt.subplots(figsize=(10, 10))
    
    # Draw grid
    for i in range(grid_size + 1):
        ax.axhline(i, color='lightgray', linewidth=0.5)
        ax.axvline(i, color='lightgray', linewidth=0.5)
    
    # Set limits
    ax.set_xlim(-0.5, grid_size - 0.5)
    ax.set_ylim(-0.5, grid_size - 0.5)
    ax.set_aspect('equal')
    ax.invert_yaxis()  # So (0,0) is at top-left
    
    # Generate colors for each walker
    colors = plt.cm.tab20(np.linspace(0, 1, len(walkers)))
    
    # Plot walkers
    for i, walker in enumerate(walkers):
        color = colors[i]
        
        if show_trails and iteration is not None:
            # Show trail up to current iteration
            trail = walker.path[:iteration+1] if iteration is not None else walker.path
            if len(trail) > 1:
                trail_x, trail_y = zip(*trail)
                ax.plot(trail_x, trail_y, color=color, alpha=0.3, linewidth=1)
        
        if show_paths:
            # Show full path
            path_x, path_y = zip(*walker.path)
            ax.plot(path_x, path_y, color=color, alpha=0.5, linewidth=1.5)
        
        # Current position
        if iteration is not None:
            current_pos = walker.path[min(iteration, len(walker.path)-1)]
        else:
            current_pos = walker.path[-1]
        
        # Draw walker as a circle
        circle = plt.Circle(current_pos, 0.3, color=color, zorder=5)
        ax.add_patch(circle)
        
        # Add walker ID label
        ax.text(current_pos[0], current_pos[1], str(walker.walker_id), 
                ha='center', va='center', fontsize=8, color='white', 
                weight='bold', zorder=6)
    
    ax.set_title(f"Random Walkers on {grid_size}x{grid_size} Grid" + 
                 (f" - Iteration {iteration+1}/{len(walkers[0].path)}" if iteration is not None else ""),
                 fontsize=14, fontweight='bold')
    ax.set_xlabel("X Position")
    ax.set_ylabel("Y Position")
    ax.grid(True, alpha=0.3)
    
    plt.tight_layout()
    return fig

# Main app logic
if st.sidebar.button("Run Simulation"):
    with st.spinner("Simulating walkers..."):
        walkers = simulate_walkers(num_walkers, num_iterations, grid_size)
    
    # Display statistics
    col1, col2, col3, col4 = st.columns(4)
    
    with col1:
        st.metric("Walkers", num_walkers)
    with col2:
        st.metric("Iterations", num_iterations)
    with col3:
        avg_distance = np.mean([np.sqrt((w.path[-1][0] - w.path[0][0])**2 + 
                                        (w.path[-1][1] - w.path[0][1])**2) 
                               for w in walkers])
        st.metric("Avg Distance", f"{avg_distance:.2f}")
    with col4:
        max_distance = np.max([np.sqrt((w.path[-1][0] - w.path[0][0])**2 + 
                                       (w.path[-1][1] - w.path[0][1])**2) 
                              for w in walkers])
        st.metric("Max Distance", f"{max_distance:.2f}")
    
    # Visualization options
    viz_option = st.radio(
        "Visualization Mode",
        ["Final State", "Animated"],
        horizontal=True
    )
    
    if viz_option == "Final State":
        fig = plot_walkers(walkers, grid_size, show_paths, show_trails)
        st.pyplot(fig)
        plt.close(fig)
    else:
        # Animated visualization
        st.markdown("### Animated Walk")
        
        # Create placeholder for animation
        animation_placeholder = st.empty()
        
        # Create frames
        frames = []
        for i in range(len(walkers[0].path)):
            fig = plot_walkers(walkers, grid_size, show_paths, show_trails, iteration=i)
            buf = io.BytesIO()
            fig.savefig(buf, format='png', dpi=100, bbox_inches='tight')
            buf.seek(0)
            frames.append(buf)
            plt.close(fig)
        
        # Display animation
        frame_idx = st.slider("Frame", 0, len(walkers[0].path)-1, 0, 
                             key="frame_slider")
        animation_placeholder.image(frames[frame_idx], use_container_width=True)
        
        # Auto-play option
        if st.button("Play Animation"):
            progress_bar = st.progress(0)
            for i in range(len(walkers[0].path)):
                animation_placeholder.image(frames[i], use_container_width=True)
                progress_bar.progress((i + 1) / len(walkers[0].path))
                import time
                time.sleep(animation_speed / 1000)
    
    # Show path data
    with st.expander("View Walker Paths Data"):
        for i, walker in enumerate(walkers):
            st.write(f"**Walker {walker.walker_id}**:")
            st.write(f"Start: {walker.path[0]}, End: {walker.path[-1]}")
            st.write(f"Path length: {len(walker.path)} steps")
            st.write("---")

else:
    st.info("👈 Adjust the controls in the sidebar and click 'Run Simulation' to start!")


