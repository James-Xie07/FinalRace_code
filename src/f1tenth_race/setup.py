from setuptools import setup, find_packages

package_name = 'f1tenth_race'

setup(
    name=package_name,
    version='0.0.0',
    packages=find_packages(),  # Automatically finds 'scripts', 'modules', etc.
    data_files=[
        ('share/ament_index/resource_index/packages',
         ['resource/' + package_name]),
        ('share/' + package_name, ['package.xml']),
    ],
    install_requires=['setuptools', 'filterpy'],
    zip_safe=True,
    maintainer='vaithak Vaibhav Thakkar',
    maintainer_email='vaithak@seas.upenn.edu, vaibhav.thakkar.22.12.99@gmail.com',
    description='F1TENTH race stack adapted from the 2025 UPenn implementation',
    license='MIT',
    tests_require=['pytest'],
    entry_points={
        'console_scripts': [
            'opponent_detection_node = scripts.opponent_detection:main',
            'opponent_tracking_node = scripts.opponent_tracking:main',
        ],
    },
)

