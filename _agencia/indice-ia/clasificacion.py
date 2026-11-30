# Clasificación manual de cada dominio (revisada el 30-nov-2026).
# categoria: directorio | prestador | medio | academico | info_salud | redes | otros
# pais: CO = Colombia, EXT = otro país, INT = plataforma internacional
C = {}
def add(cat, pais, *doms):
    for d in doms: C[d] = (cat, pais)
add("directorio","CO","doctoralia.co","topdoctors.com.co","medicosdoc.com")
add("directorio","EXT","doctoralia.es","doctoralia.cl","doctoralia.com.mx","doctoralia.com.br","topdoctors.es","topdoctors.mx")
add("directorio","INT","whatclinic.com","flymedi.com","agendapro.com","realself.com","fresha.com","placidway.com","cuantomecuesta.com",
    "us-uk.bookimed.com","es.bookimed.com","de.bookimed.com","it.bookimed.com","pt.bookimed.com","medicaltourismpackages.com",
    "clinics.chatfuel.com","lyfboat.com","cashpay-health-directory.vercel.app","thepricer.org")
add("prestador","CO","cafam.com.co","hptu.org","valledellili.org","centrolab.com.co","daviddelgadocirujano.com","bogotalaser.com",
    "escanografia.com","hectorgarcia.squarespace.com","bnv.nativatargets.com")
add("prestador","EXT","quironsalud.com","teknon.quironsalud.com","teknon.es","mayoclinic.org","cun.es","rededorsaoluiz.com.br","cvmus.com",
    "cuf.pt","lmrcirurgiaplastica.pt","apollohospitals.com","baptisthealth.net","veintreatmentclinic.com","lipocura.de","sanitas.es")
add("medio","CO","eltiempo.com","elheraldo.co","larepublica.co","elpais.com.co","publimetro.co","portafolio.co","noticiasrcn.com",
    "vanguardia.com","elcolombiano.com","semana.com","cambiocolombia.com","occidente.co")
add("medio","EXT","montevideo.com.uy","lacapital.com.ar","chicmagazine.com.mx","elcomercio.pe","24horas.cl","eluniverso.com","americatv.com.pe",
    "marie-claire.es","observador.cr","elmostrador.cl","biobiochile.cl","hola.com","caras.perfil.com","correiobraziliense.com.br","que.es",
    "dplnews.com","lamenteesmaravillosa.com","guiadeprensa.com")
add("academico","CO","repository.icesi.edu.co","bibliotecadigital.udea.edu.co","revistas.ces.edu.co","kujane.minciencias.gov.co",
    "repository.urosario.edu.co","revistas.udea.edu.co","icesi.edu.co","revista.asocolderma.org.co")
add("academico","EXT","ru.dgb.unam.mx","revangiologia.sld.cu","revistaangiologia.es","redalyc.org","scielo.br","scielo.org.mx","pmc.ncbi.nlm.nih.gov",
    "doaj.org","core.ac.uk","medigraphic.com","cochranelibrary.com","bdtd.uerj.br:8443","repositorio.pucgoias.edu.br","biblioteca.medicina.usac.edu.gt",
    "revistacirugia.org","docs.bvsalud.org","pubmed.ncbi.nlm.nih.gov","dialnet.unirioja.es","bjihs.emnuvens.com.br","portal.afya.com.br",
    "rsdjournal.org","ensaiosclinicos.gov.br","idonline.emnuvens.com.br","new.scielo.br","fcmsantacasasp.edu.br","bdm.ufpa.br",
    "plataforma.revistacirugia.cl","revistacirugia.cl","repositorio.ufmg.br","repositorio.ues.edu.sv","repositorio.uwiener.edu.pe",
    "repositorio.upn.edu.pe","blogs.bmj.com")
add("info_salud","CO","asocolderma.org.co","invima.gov.co")
add("info_salud","EXT","cirurgiaplastica.org.br","tuasaude.com","mdsaude.com","cigna.com","phlebology.de","nutricion.org","lipedema.org","library.lipedema.org",
    "kerkoapp.lipedema.org","kidshealth.org","obesitymedicine.org","radiologyinfo.org","plasticsurgery.org","nhlbi.nih.gov","dentaly.org")
add("redes","INT","co.linkedin.com","medium.com")
add("otros","CO","farmatodo.com.co","falabella.com.co","emagister.com.co")
add("otros","EXT","sears.com.mx","carecredit.com","medtronic.com","2x3.cl","primor.eu","empiremedicaltraining.com","escavador.com",
    "participacion.puertodelrosario.org","justanswer.es")
add("otros","INT","docs.google.com","tfw.yousmartthing.com","connectamericas.com")
NOMBRE = {"directorio":"Directorios y plataformas de reserva","prestador":"Webs propias de clínicas, hospitales o médicos",
  "medio":"Medios de comunicación","academico":"Universidades y revistas científicas","info_salud":"Portales de información de salud, sociedades y entidades",
  "redes":"Redes sociales y blogs","otros":"Otros (tiendas, cursos, financiación)"}
