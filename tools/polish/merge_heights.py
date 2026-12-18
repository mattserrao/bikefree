"""Git merge driver for tools/sources/heights.bin.gz: the union of both sides' heights (two polishers each recorded their own routes').

    git config merge.heights.driver "python3 tools/polish/merge_heights.py %A %B"; git config merge.ours.driver true      (once a clone; .gitattributes names them)
"""
import os, sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'citylib'))
import sources as S
mine, theirs = map(os.path.abspath, sys.argv[1:3])
S.HEIGHTS = theirs; S._new.update(S._load()); S.HEIGHTS = mine; S._write()
