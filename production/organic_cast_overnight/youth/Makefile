CXX ?= g++
CXXFLAGS ?= -O3 -std=c++17 -fPIC -fopenmp
.PHONY: raster clean
raster: work/raster.so
work/raster.so: src/raster.cpp
	mkdir -p work
	$(CXX) $(CXXFLAGS) -shared $< -o $@
clean:
	rm -f work/raster.so
