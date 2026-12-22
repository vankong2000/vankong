"""Minimal Blender setup for the IF OXYGEN 60 FPS backend."""
import bpy

def configure_scene(scene=None):
    scene = scene or bpy.context.scene
    scene.render.resolution_x = 1920
    scene.render.resolution_y = 1080
    scene.render.resolution_percentage = 100
    scene.render.fps = 60
    scene.render.image_settings.file_format = 'FFMPEG'
    scene.render.ffmpeg.format = 'MPEG4'
    scene.render.ffmpeg.codec = 'H264'
    return scene

if __name__ == '__main__':
    configure_scene()
