import sys, pathlib, tempfile, contextlib, io
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1]))
if sys.platform == 'win32':
    sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1] / 'windows'))
    import launch
    from unittest.mock import patch
    with patch.object(launch.msvcrt, 'kbhit', return_value=True), patch.object(launch.msvcrt, 'getwch', side_effect=['\xe0','P','\r','\x1b','Q']):
        assert [launch.read_key() for _ in range(4)] == ['down','enter','esc','q']
    studio = launch.WindowsStudio()
else:
    import ascii_studio
    studio = ascii_studio.Studio()
import ascii_studio as app
with tempfile.TemporaryDirectory() as tmp, contextlib.redirect_stdout(io.StringIO()) as output:
    app.EXPORTS = pathlib.Path(tmp)
    studio.draw()
    assert 'ASCII STUDIO' in output.getvalue()
    studio.handle('down')
    assert studio.selected == 1
    path = app.EXPORTS / 'test video.avi'
    writer = app.cv2.VideoWriter(str(path), app.cv2.VideoWriter_fourcc(*'MJPG'), 10, (64,48))
    assert writer.isOpened()
    for i in range(10):
        writer.write(app.np.full((48,64,3), i*20, dtype='uint8'))
    writer.release()
    studio.import_video(app.clean_path('"'+str(path)+'"'))
    assert app.load_export(studio.target)[2] == 10
    assert not studio.handle('q')
