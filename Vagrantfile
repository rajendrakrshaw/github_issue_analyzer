Vagrant.configure("2") do |config|
  # Use Ubuntu 20.04 (focal64)
  config.vm.box = "ubuntu/focal64"

  # Use public network (change as needed)
  # config.vm.network "public_network", ip: "192.168.86.19"
   config.vm.network "private_network", ip: "192.168.56.13"

  # VM Resources
  config.vm.provider "virtualbox" do |vb|
    vb.memory = "8192"
    vb.cpus = 4
  end

  # Shared folder
  config.vm.synced_folder "./", "/mnt/components/application", type: "virtualbox",
    mount_options: ["dmode=777,fmode=666"],
    rsync__exclude: ["node_modules", "dist", ".next", "tmp"]

  # Provision Docker manually (not via get.docker.com script)
  config.vm.provision "shell", inline: <<-SHELL
    # Update system
    sudo apt-get update -y
    sudo apt-get install -y ca-certificates curl gnupg lsb-release

    # Create keyrings directory
    sudo install -m 0755 -d /etc/apt/keyrings

    # Add Docker’s official GPG key
    curl -fsSL https://download.docker.com/linux/ubuntu/gpg | \
      sudo gpg --dearmor -o /etc/apt/keyrings/docker.gpg

    # Add Docker APT repository
    echo "deb [arch=$(dpkg --print-architecture) signed-by=/etc/apt/keyrings/docker.gpg] \
      https://download.docker.com/linux/ubuntu focal stable" | \
      sudo tee /etc/apt/sources.list.d/docker.list > /dev/null

    # Install Docker and Docker Compose v2
    sudo apt-get update -y
    sudo apt-get install -y docker-ce docker-ce-cli containerd.io \
      docker-buildx-plugin docker-compose-plugin

    # Add vagrant user to docker group (for non-root usage)
    sudo usermod -aG docker vagrant
  SHELL
end