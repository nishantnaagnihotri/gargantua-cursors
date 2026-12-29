.PHONY: all build test preview
all: build

build:
	mkdir -p build
	$(CC) -shared -fPIC -O3 src/disk.c -lm -o build/disk.so
	cd build && python3 ../src/art.py && python3 ../src/flow.py
	tar -czf build/Gargantua-Gravity.tar.gz -C build Gargantua-Gravity

test: build
	python3 tests/cursors.py
	node tests/extension.js
	python3 tests/install.py

preview: build
	python3 src/show.py
