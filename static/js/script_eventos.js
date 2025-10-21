function mostrarMapa(local) {
    const mapa = document.getElementById("mapa");
    const locais = {
      marcozero: "https://www.google.com/maps/embed?pb=!1m18!1m12!1m3!1d3970.949976519883!2d-34.873663739413466!3d-8.063166991931046!2m3!1f0!2f0!3f0!3m2!1i1024!2i768!4f13.1!3m3!1m2!1s0x7ab18a48f03c145%3A0xef4ac38fd080a24!2sPra%C3%A7a%20do%20Marco%20Zero!5e1!3m2!1spt-BR!2sbr!4v1760303107416!5m2!1spt-BR!2sbr",
      caisdosertao: "https://www.google.com/maps/embed?pb=!1m18!1m12!1m3!1d3950.4030838665003!2d-34.87257958941354!3d-8.060302091933812!2m3!1f0!2f0!3f0!3m2!1i1024!2i768!4f13.1!3m3!1m2!1s0x7ab18a24fe6ec27%3A0xbf67f7d56acfbd5d!2sCentro%20Cultural%20Cais%20do%20Sert%C3%A3o!5e0!3m2!1spt-BR!2sbr!4v1760303012865!5m2!1spt-BR!2sbr",
      ong: ""
    };
    mapa.src = locais[local];
  }