"""Run the separately written verifier in the accepted V2 source context."""
import sys
import round38b
import verify38

if __name__=='__main__':verify38.main(int(sys.argv[1]) if len(sys.argv)>1 else 3)
