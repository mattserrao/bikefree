"""The common shape of a one-route scene script, tools/<id>_scenes.py: a base scene to start from, the route's own folder to dress it, and a main that writes routes/scenes/<id>.json.

    import route_scene as RS
    def myroute():
        S = RS.base('myroute', 'My Route', 'Region, Country', '', 1234)      # id, title, region, description, seed
        from myroute import scene                                            # tools/myroute/scene.py: dress(S) calls each part's apply(S, api)
        return scene.dress(S)
    SCENES = {'myroute': myroute}
    if __name__ == '__main__': RS.main(SCENES)

`python3 tools/new_region.py start --single myroute "My Route" "Region, Country"` writes that script and the folder. Base and main are tools/italy_scenes.py's own, where they grew up, so a route written this way
comes out as its older neighbours do (nile_scenes.py, lombardy_scenes.py …, which call italy_scenes themselves)."""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import italy_scenes as I
base = I.base


def main(scenes):
    """Writes the scenes ({id: function}) named on the command line, or all of them."""
    I.SCENES = scenes; I.main()
